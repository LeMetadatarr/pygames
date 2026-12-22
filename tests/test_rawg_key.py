"""The RAWG key is in the request URL and must not leave it."""
import logging
import socket
import traceback

import pytest
import requests

from pygames.harvest.rawg_games import RAWGGamesSource

KEY = "DUMMY key/+9"
FORMS = ("DUMMY", "key%2F%2B9", "key/+9")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("a test reached the network")

    monkeypatch.setattr(socket.socket, "connect", refuse)


class _Adapter(requests.adapters.BaseAdapter):
    def __init__(self, failure):
        super().__init__()
        self.failure, self.urls = failure, []

    def send(self, request, **kwargs):
        self.urls.append(request.url)
        if self.failure == "connection":
            try:
                raise OSError(f"reset while reading {request.url}")
            except OSError as inner:
                raise requests.ConnectionError(
                    f"Max retries exceeded with url: {request.url} (x)",
                    request=request) from inner
        response = requests.Response()
        response.request, response.url = request, request.url
        response.status_code = 401
        response._content = b"{}"
        if self.failure == "redirect":
            response.headers["Location"] = request.url
        return response

    def close(self):
        pass


def _source(monkeypatch, failure):
    monkeypatch.setenv("RAWG_KEY", f"  {KEY}\n")
    source = RAWGGamesSource(delay=0)
    source.backoff_base = 0
    adapter = _Adapter(failure)
    source.session().mount("https://", adapter)
    return source, adapter


def _everything(exc):
    parts = [str(exc), repr(exc.args), "".join(traceback.format_exception(exc))]
    parts += [_everything(held) for held in (exc.__cause__, exc.__context__) if held]
    if exc.response is not None:
        parts += [exc.response.url, str(dict(exc.response.headers)),
                  exc.response.request.url]
    if exc.request is not None:
        parts.append(exc.request.url)
    return "\n".join(parts)


@pytest.mark.parametrize("failure,error", [
    ("status", requests.HTTPError),
    ("redirect", requests.HTTPError),
    ("connection", requests.ConnectionError),
])
def test_no_error_or_log_holds_the_key(monkeypatch, caplog, failure, error):
    source, adapter = _source(monkeypatch, failure)
    with caplog.at_level(logging.INFO), pytest.raises(error) as caught:
        source.fetch(1)
    assert "key=DUMMY" in adapter.urls[0]
    text = _everything(caught.value) + caplog.text
    assert "key=***" in caplog.text and "key=***" in str(caught.value)
    assert not [form for form in FORMS if form in text]


def test_no_file_of_a_failed_run_holds_the_key(monkeypatch, tmp_path, caplog):
    source, _ = _source(monkeypatch, "status")
    with caplog.at_level(logging.INFO):
        try:
            source.run(output_dir=tmp_path)
        except requests.HTTPError as exc:
            assert not [f for f in FORMS if f in _everything(exc)]
    assert "key=***" in caplog.text
    text = caplog.text + "".join(
        p.read_text() for p in tmp_path.rglob("*") if p.is_file())
    assert not [form for form in FORMS if form in text]


def test_key_is_stripped(monkeypatch):
    monkeypatch.setenv("RAWG_KEY", " DUMMY\r\n")
    assert RAWGGamesSource().api_key == "DUMMY"
