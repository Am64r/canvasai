#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCHOOL="$(cat "$ROOT/schools/active.txt" 2>/dev/null || echo ciee)"
SCHOOL_ENV="$ROOT/schools/$SCHOOL/.env"
if [ ! -f "$SCHOOL_ENV" ]; then
  echo "Missing school env: $SCHOOL_ENV (see schools/$SCHOOL/env.template)" >&2
  exit 1
fi
set -a
. "$SCHOOL_ENV"
set +a
cd "$ROOT/canvas-mcp"
exec .venv/bin/python "$ROOT/canvasai_server.py"
