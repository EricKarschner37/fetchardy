# fetchardy

Downloads Jeopardy! games from [J! Archive](https://www.j-archive.com) as JSON and serves them over HTTP.

## Commands

```sh
python fetchardy.py get-latest [count]   # download up to `count` games after the newest stored one (default 10)
python fetchardy.py get <game_id>        # download one game
```

Games are written to `$J_GAME_ROOT/<game_id>.json` (default `games/`).

## HTTP API

Read-only endpoints for other sites, such as a practice app, to load stored games:

| Route | Returns |
| --- | --- |
| `GET /api/games` | `{"game_ids": [...]}`, every stored game id, ascending |
| `GET /api/games/<game_id>` | `{"game_id": ..., "rounds": [...]}`, or 404 if it is not stored |
| `GET /api/games/random` | a random stored game in the same shape, or 404 if none are stored |

`/api/*` responses carry CORS headers so browsers on other hosts can read them.
Set `CORS_ALLOWED_ORIGINS` to a comma-separated list of origins to restrict this; it defaults to any origin.

`GET /<game_id>` still downloads that game into the store.

## Tests

```sh
pip install -r requirements.txt -r requirements-dev.txt
DD_TRACE_ENABLED=false pytest
```
