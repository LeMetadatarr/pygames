# Dataset fields
<!-- agent-hint
covers: the fields of steam_games and rawg_games rows
source: pygames/harvest/steam_games.py (map_row, _apply_detail), pygames/harvest/rawg_games.py (map_row)
generated: no
verify: python ../.github/scripts/check_examples.py
see: harvest.md
-->

Each harvester writes one JSON object for each game to `<harvester>.jsonl`.

## steam_games

| Field | Type | Value |
| :--- | :--- | :--- |
| `steam_appid` | integer | Steam application id, the unique key |
| `name`, `developer`, `publisher` | string or null | from SteamSpy |
| `score_rank` | integer, string or null | from SteamSpy, null when empty |
| `positive_reviews`, `negative_reviews` | integer or null | review counts |
| `owners` | string or null | range of owners, for example `0 .. 20,000` |
| `average_playtime_forever`, `average_playtime_2weeks`, `median_playtime_forever` | integer or null | minutes |
| `price_usd` | float or null | US dollars. A free game has `0.0`. A game without a price has `null`. |
| `discount_pct` | string or null | discount in percent, as SteamSpy sends it |
| `ccu` | integer or null | concurrent users |

The next fields come from the Steam store and need `--enrich`. Without it, `genres` and `categories` are empty lists and the others are `null`. When the store gives a price, it replaces `price_usd`.

| Field | Type |
| :--- | :--- |
| `type` | string |
| `genres`, `categories` | list of strings |
| `release_date` | string |
| `is_free`, `platforms_windows`, `platforms_mac`, `platforms_linux` | boolean |
| `metacritic_score` | integer or null |
| `short_description` | string |

## rawg_games

| Field | Type | Value |
| :--- | :--- | :--- |
| `rawg_id` | integer | RAWG game id, the unique key |
| `slug`, `name` | string or null | |
| `released` | string or null | release date |
| `metacritic` | integer or null | Metacritic score |
| `rating`, `rating_top` | number or null | RAWG user rating and the top of its scale |
| `ratings_count` | integer or null | |
| `esrb_rating` | string or null | ESRB rating name |
| `genres`, `platforms`, `stores` | list of strings | |
| `tags` | list of strings | up to 20 English tags |
| `background_image` | string or null | image URL |
| `entity_type` | string | always `video_game` |

---
[← Prev](harvest.md) · [Home](index.md)
