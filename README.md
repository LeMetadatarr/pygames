# pygames
<!-- agent-hint
covers: what pygames is, how to install it and one first run
source: pygames/harvest/__init__.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pygames harvests video-game catalogs into JSONL files. It has two harvesters:

| Harvester | Source | Key |
| :--- | :--- | :--- |
| `steam_games` | The game list of [SteamSpy](https://steamspy.com), with optional details from the Steam store | None |
| `rawg_games` | The game list of [RAWG](https://rawg.io/apidocs) | `RAWG_KEY` |

It is not a client for single queries. It has no call to search for one game. The `pygames` library for writing games is a different project.

You are responsible for the terms of [SteamSpy](https://steamspy.com/about), [Steam](https://store.steampowered.com/subscriber_agreement/) and [RAWG](https://rawg.io/apidocs).

## Install

You need Python 3.11 or later. Install from a clone. Do not install `pygames` from PyPI: that is the other project.

```bash
git clone https://github.com/LeMetadatarr/pygames
cd pygames
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Quickstart

This command reads one page of SteamSpy, then stops.

```bash
pygames-harvest steam_games --output data --limit 1
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Run a harvest](docs/harvest.md) | Commands, options, rate limits, resume, errors and publication |
| [Dataset fields](docs/dataset.md) | The fields of each row |

## License

Apache-2.0
