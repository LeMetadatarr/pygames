# AGENTS.md

pygames holds two harvestkit sources for video-game catalogs.

| Path | Content |
| :--- | :--- |
| `pygames/harvest/steam_games.py` | SteamSpy list and Steam store details |
| `pygames/harvest/rawg_games.py` | RAWG list and the key mask |
| `pygames/harvest/__init__.py` | the `pygames-harvest` command |
| `docs/` | user documentation and made-up response fixtures |

## Commands

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow -e ".[test]"
pytest tests/ -q
git clone https://github.com/LeMetadatarr/.github ../.github  # once
python ../.github/scripts/check_examples.py
```

The checker runs the Python examples of the README and the docs against `docs/fixtures/responses.json`, without network.

## Rules

- Do not edit `version.py`.
- Keep the SteamSpy delay at 60 seconds or more.
- Do not put a real key in a file or a log.
- Do not install or publish the PyPI name `pygames`. It belongs to another project.
- When you change a row field, change `docs/dataset.md`.
