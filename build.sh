#!/usr/bin/env bash
# Refresh the changelog from data.gov.il. Safe to re-run; idempotent by design.
#   ./build.sh              fetch, translate what's new, rebuild
#   ./build.sh --offline    rebuild from the cached catalogue + translations only
#   ./build.sh --no-translate   fetch and rebuild, leave translations untouched
set -euo pipefail
cd "$(dirname "$0")"

MODE="${1:-}"
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python

if [ "$MODE" != "--offline" ]; then
  "$PY" scripts/fetch_catalogue.py
fi

# data/translations.json is this repo's own cache and the only copy of the English
# text — never overwrite it from elsewhere. It was seeded once from
# Israel-Open-Data-Catalogue-Translations; new datasets are translated in place,
# and untouched entries cost nothing because the step is hash-incremental.
if [ "$MODE" != "--no-translate" ] && [ "$MODE" != "--offline" ]; then
  if [ -n "${OPENAI_API_KEY:-}${OPENROUTER_API_KEY:-}" ]; then
    if [ ! -x .venv/bin/python ]; then
      echo "note: no venv — create one with 'uv venv .venv && uv pip install -r requirements.txt'" >&2
    fi
    "$PY" scripts/translate.py
  else
    echo "note: no OPENAI_API_KEY/OPENROUTER_API_KEY, skipping translation" >&2
  fi
fi

"$PY" scripts/build_changelog.py
