"""Delay, detail retries, free prices and a second run, with no network."""
import io
import json

import pytest
import requests

from pygames.harvest import steam_games
from pygames.harvest.rawg_games import RAWGGamesSource
from pygames.harvest.steam_games import SteamGamesSource

APP = {"appid": 620, "name": "Portal 2", "price": "0"}


def answer(monkeypatch, replies):
    """Serve *replies(url)* as ``(status, json)``; return the URLs asked."""
    asked = []

    def send(self, request, **kwargs):
        asked.append(request.url)
        status, body = replies(request.url)
        response = requests.Response()
        response.status_code, response.url = status, request.url
        response.raw = io.BytesIO(json.dumps(body).encode())
        return response

    monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", send)
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    return asked


def store(details):
    """SteamSpy with one app; the store answers *details* in turn."""
    def reply(url):
        if "steamspy" in url:
            return 200, {"620": APP} if "page=0" in url else {}
        return details.pop(0) if len(details) > 1 else details[0]
    return reply


def enriched():
    source = SteamGamesSource()
    source.enrich = True
    return source


FREE = (200, {"620": {"success": True, "data": {"is_free": True, "type": "game"}}})


def test_delay_respects_the_steamspy_limit():
    assert SteamGamesSource.default_delay >= 60


def test_details_are_asked_again_after_429(monkeypatch):
    answer(monkeypatch, store([(429, None), FREE]))
    rows, _ = enriched().fetch(0)
    assert rows[0]["type"] == "game"


def test_lasting_429_stops_the_run_and_saves_no_row(monkeypatch, tmp_path):
    answer(monkeypatch, store([(429, None)]))
    with pytest.raises(RuntimeError, match="HTTP 429"):
        enriched().run(tmp_path)
    assert not (tmp_path / "steam_games.jsonl").exists()


def test_a_free_game_keeps_its_price(monkeypatch):
    answer(monkeypatch, store([FREE]))
    rows, _ = enriched().fetch(0)
    assert rows[0]["price_usd"] == 0.0


@pytest.mark.parametrize("cls", [SteamGamesSource, RAWGGamesSource])
def test_a_second_run_fetches_nothing(monkeypatch, tmp_path, cls):
    def reply(url):
        if "rawg" in url:
            return 200, {"results": [{"id": 1}], "next": None}
        return store([FREE])(url)

    asked = answer(monkeypatch, reply)
    assert cls(delay=0).run(tmp_path) == 1
    asked.clear()
    assert cls(delay=0).run(tmp_path) == 1
    assert not asked


@pytest.mark.parametrize("entry, price", [
    ({"price": "0"}, 0.0), ({"price": "999"}, 9.99), ({"price": None}, None), ({}, None),
])
def test_only_a_price_of_zero_is_free(entry, price):
    assert SteamGamesSource().map_row("620", entry)["price_usd"] == price


def test_details_are_asked_again_after_a_server_error(monkeypatch):
    answer(monkeypatch, store([(503, None), FREE]))
    rows, _ = enriched().fetch(0)
    assert rows[0]["type"] == "game"


def test_no_details_in_the_store_is_a_skip(monkeypatch, tmp_path):
    asked = answer(monkeypatch, store([(200, {"620": {"success": False}})]))
    assert enriched().run(tmp_path) == 1
    assert len([url for url in asked if "appdetails" in url]) == 1


def test_a_lasting_server_error_resumes_at_the_game(monkeypatch, tmp_path):
    status = {"2": 503}

    def reply(url):
        if "steamspy" in url:
            games = {i: {"appid": int(i), "price": "0"} for i in ("1", "2")}
            return 200, games if "page=0" in url else {}
        appid = url.split("appids=")[1].split("&")[0]
        return status.get(appid, 200), {appid: {"success": True, "data": {"type": "game"}}}

    asked = answer(monkeypatch, reply)
    with pytest.raises(RuntimeError, match="HTTP 503"):
        enriched().run(tmp_path)
    data = tmp_path / "steam_games.jsonl"
    assert [json.loads(line)["steam_appid"] for line in data.read_text().splitlines()] == [1]
    assert json.loads((tmp_path / "steam_games_checkpoint.json").read_text())["cursor"] == 0

    status.clear()
    asked.clear()
    assert enriched().run(tmp_path) == 2
    assert [url.split("appids=")[1][0] for url in asked if "appdetails" in url] == ["2"]
    rows = [json.loads(line) for line in data.read_text().splitlines()]
    assert [(row["steam_appid"], row["type"]) for row in rows] == [(1, "game"), (2, "game")]
