#!/bin/bash
set -e
SCHOOL="${1:?Usage: switch-school.sh ciee|cornell}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ ! -f "$ROOT/schools/$SCHOOL/.env" ]; then
  echo "No .env for '$SCHOOL' yet. Create it from schools/$SCHOOL/env.template (add your token from that school's Canvas settings), then retry." >&2
  exit 1
fi
echo "$SCHOOL" > "$ROOT/schools/active.txt"
echo "Active school: $SCHOOL"
