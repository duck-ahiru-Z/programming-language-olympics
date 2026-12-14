#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ $# -gt 1 || ( $# -eq 1 && $1 != --install ) ]]; then
  echo 'Usage: bash setup.sh [--install]' >&2; exit 2
fi
bash scripts/setup.sh "$@"
