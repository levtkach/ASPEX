set -e
cd /app
if [ -n "${RUN_MIGRATIONS:-1}" ]; then
  alembic upgrade head 2>/dev/null || true
fi
exec uvicorn app.main:app --host 0.0.0.0 --port 8001
