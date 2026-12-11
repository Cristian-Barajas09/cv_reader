# AGENTS.md

## Commands
- Sync deps: `uv sync` (uses `uv`; Python `>=3.14` per `pyproject.toml`).
- Run dev API: `uv run fastapi dev src` (or `just serve`).
- Start local model server: `just start-model` (PowerShell recipe; launches `llama-server` on `:8080` with a machine-specific GGUF path in `justfile`).
- Run tests: `uv run pytest` (configured in `pytest.ini` with repo root on `pythonpath` and `testpaths = tests`).

No lint or typecheck tooling is configured.

## Runtime notes
- `src/config/env.py` creates `AppSettings()` at import time; `.env` must provide `MODEL_BASE_URL` and `MODEL_NAME` or the app fails to import.
- LLM calls go through `src/infrastructure/dependencies/ai_model.py` (OpenAI-compatible client, JSON response mode, dummy API key). Processing depends on a reachable local model server.
- Uploads are PDF-only and saved under `./media/` (gitignored, created at runtime).

## Code map / flow
- Entrypoint: `src/__init__.py` (`app = FastAPI()`); `fastapi dev src` targets this package.
- `POST /` accepts multipart `file` (PDF) + `channel_id` (UUID), stores the file, then schedules background CV processing.
- Background task (`process_the_curriculumn_vitae`): MarkItDown conversion -> prompt from `src/config/constants.py` -> model response parsed as `DataResponse[ReviewModelSchema]` (`src/presentation/schemas/*`) -> JSON pushed to the websocket channel.
- WebSocket `/ws/{channel}` must use the same `channel_id` as the upload to receive the result; `GET /{file_name}` serves saved PDFs from `./media/`.
