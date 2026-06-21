$ErrorActionPreference = "Stop"
python -m uv sync
python -m uv run alembic upgrade head
python -m uv run uvicorn app.main:app --host 127.0.0.1 --port 8000

