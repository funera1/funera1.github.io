#!/bin/sh
# Build the bibliography before starting Jekyll. With Docker, dependencies are bundled.
set -eu
cd "$(dirname "$0")/.."
"${BIBLIOGRAPHY_PYTHON:-python3}" scripts/build_publications.py
command="${1:-serve}"
if [ "$#" -gt 0 ]; then shift; fi
case "$command" in
  build|serve) exec bundle exec jekyll "$command" "$@" ;;
  *) echo 'Usage: sh scripts/site.sh [build|serve] [Jekyll options...]' >&2; exit 2 ;;
esac
