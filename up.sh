#!/usr/bin/env bash
# Start Postgres and the LiteLLM proxy in Docker on the host network (my local replacement for a cloud deploy).
# Master key + DB password are generated into $NW_LITELLM_STATE/.env.local (default ~/.nw-litellm), never into the repo.
set -euo pipefail
cd "$(dirname "$0")"
S=${NW_LITELLM_STATE:-$HOME/.nw-litellm}; mkdir -p "$S"; chmod 700 "$S"   # secrets + ports live outside the repo
PG=${PGPORT:-$(cat "$S/.pgport" 2>/dev/null || echo 5433)}; PORT=${PORT:-$(cat "$S/.port" 2>/dev/null || echo 4000)}
OLLAMA=${OLLAMA_API_BASE:-http://127.0.0.1:11500}
[ -f "$S/.env.local" ] || { echo "LITELLM_MASTER_KEY=sk-$(openssl rand -hex 16)" > "$S/.env.local"; echo "PGPASS=$(openssl rand -hex 12)" >> "$S/.env.local"; }
. "$S/.env.local"
docker rm -f nw-litellm-pg nw-litellm >/dev/null 2>&1 || true
docker run -d --name nw-litellm-pg --network host -e POSTGRES_PASSWORD=$PGPASS -e POSTGRES_DB=litellm \
  postgres:16 -p $PG >/dev/null
until docker exec nw-litellm-pg pg_isready -p $PG -q; do sleep 1; done
docker run -d --name nw-litellm --network host \
  -e LITELLM_MASTER_KEY=$LITELLM_MASTER_KEY -e OLLAMA_API_BASE=$OLLAMA \
  -e DATABASE_URL=postgresql://postgres:$PGPASS@127.0.0.1:$PG/litellm \
  -e STORE_MODEL_IN_DB=False \
  -v "$PWD/config.yaml:/app/config.yaml:ro" ghcr.io/berriai/litellm:main-stable \
  --config /app/config.yaml --port $PORT >/dev/null
echo "waiting for proxy on :$PORT"
for i in $(seq 1 180); do curl -sf http://127.0.0.1:$PORT/health/liveliness >/dev/null && { echo up; exit 0; }; sleep 2; done
docker logs --tail 50 nw-litellm; exit 1
