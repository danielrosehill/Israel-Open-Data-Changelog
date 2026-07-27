#!/usr/bin/env bash
# Refresh the changelog from data.gov.il. Safe to re-run; idempotent by design.
#   ./build.sh              fetch from the API, then rebuild
#   ./build.sh --offline    rebuild from the cached data/catalogue.json only
set -euo pipefail
cd "$(dirname "$0")"

if [ "${1:-}" != "--offline" ]; then
  python3 scripts/fetch_catalogue.py
fi

# English hints come from the sibling translations repo; refreshed opportunistically
# and skipped without failing the build when offline.
if [ "${1:-}" != "--offline" ]; then
  curl -sfL -m 30 -o data/translations.json \
    https://raw.githubusercontent.com/danielrosehill/Israel-Open-Data-Catalogue-Translations/main/translations.json \
    || echo "note: translations refresh failed, using cached copy" >&2
fi

python3 scripts/build_changelog.py
