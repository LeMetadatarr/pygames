# Run a harvest
<!-- agent-hint
covers: the steam_games and rawg_games harvesters, options, rate limits, resume, errors, publication
source: pygames/harvest/__init__.py:main, pygames/harvest/steam_games.py, pygames/harvest/rawg_games.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

The two harvesters run on [harvestkit](https://github.com/LeMetadatarr/harvestkit).

## Command

```bash
pygames-harvest --list
```

```bash
pygames-harvest steam_games --output data
```

```bash
RAWG_KEY=your-key pygames-harvest rawg_games --output data
```

| Option | Default | Effect |
| :--- | :--- | :--- |
| `--output DIR` | `~/.cache/metadatarr/scrapers` | Folder of the data files and the checkpoints |
| `--delay SECS` | `60` (Steam), `0.5` (RAWG) | Minimum time between list requests |
| `--limit N` | `0` (no limit) | Stop after the page that brings the file to `N` rows. A SteamSpy page has 1,000 games, a RAWG page 40. |
| `--enrich` | off | `steam_games` only: also ask the Steam store for the details of each game |
| `-v` | off | Debug messages. Do not use it with `rawg_games`, see [Key](#key). |

## Rate limits

SteamSpy permits one request for its game list in 60 seconds, and that is the default delay. With `--enrich`, the harvester sends one request to the Steam store for each game, at most one each second. A page of 1,000 games then takes more than 16 minutes.

RAWG gives each key its own request limit: see your plan.

## Key

Get a key from [RAWG](https://rawg.io/apidocs) and set it in `RAWG_KEY`. The harvester writes `***` for the key in its warnings, errors and files. With harvestkit 0.1.4a1 or older, `-v` still writes the key into the debug log ([harvestkit pull request 13](https://github.com/LeMetadatarr/harvestkit/pull/13)).

## Examples

These calls read one page. The answers below are made up.

```python
from pygames.harvest.steam_games import SteamGamesSource

source = SteamGamesSource()
source.enrich = True
rows, cursor = source.fetch(source.initial_cursor())
print(rows[0]["name"], rows[0]["price_usd"], rows[0]["genres"], cursor)
```

```text
Example Game 4.99 ['Action'] 1
```

```python
import os

from pygames.harvest.rawg_games import RAWGGamesSource

os.environ.setdefault("RAWG_KEY", "your-key")
source = RAWGGamesSource()
rows, cursor = source.fetch(source.initial_cursor())
print(rows[0]["name"], rows[0]["tags"], cursor)
```

```text
Example Game ['Demo'] None
```

The `rawg_games` harvester is tested with made-up data only. No run on the live RAWG API is recorded.

## Resume

Each harvester saves a checkpoint, `<harvester>_checkpoint.json`, after each page. Run the same command to continue. The file holds one row for each game id.

After a complete harvest, a run fetches nothing and names the file to delete, whatever options you give.

A run does not change rows that the file holds. So `--enrich` adds details only to games that are not in the file. For details on all games, harvest into a new `--output` folder.

## Errors

A list request that fails, with a network error or an HTTP error status, is sent 4 times, with waits of 10, 20 and 30 seconds. SteamSpy requests stay at least 60 seconds apart, so there each wait is 60 seconds. After the fourth failure the run stops with the `requests` exception. A run without a RAWG key stops this way with HTTP 401. A reply that is not JSON raises at once. Run the command again to continue.

With `--enrich`, a details request is sent 5 times, 60 seconds apart, after a network error, a 403, a 429 or a 5xx status. Then the harvester saves the games of the page that are finished, and asks again from the first unfinished game. When that game still gets no answer, the run stops with `RuntimeError`. The next run starts at the same game.

Another status, such as 400 or 404, gives a warning and a row without details. A game that the store does not know gives a row without details, with no warning.

## Publish to Hugging Face

The `hf` extra installs the publisher of harvestkit. `--dry-run` builds the dataset and uploads nothing.

```bash
uv pip install --prerelease=allow ".[hf]"
python -m harvestkit.publish --name steam_games --output data --dry-run
```

An upload needs `--license`. See the help of `python -m harvestkit.publish`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](dataset.md)
