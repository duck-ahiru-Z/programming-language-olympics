#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
mode=${1:-smoke}
if (( $# > 0 )); then shift; fi
runner=runner.py
case "$mode" in
  smoke) options=(--smoke --rounds 1);;
  pilot) options=(--rounds 5);;
  championship-check) runner=championship.py; options=(--smoke --rounds 1);;
  championship) runner=championship.py; options=(--rounds 10);;
  *) echo 'Usage: bash run.sh [smoke|pilot|championship-check|championship] [--languages ...] [--events ...]' >&2; exit 2;;
esac
for arg in "$@"; do
  case "$arg" in --out|--out=*|--resume|--rounds|--rounds=*|--smoke|-h|--help) echo "Unsupported option here: $arg (use runner.py directly)" >&2; exit 2;; esac
done
if [[ -z ${OLYMPICS_RESULTS_DIR:-} ]]; then
  if ! mountpoint -q /mnt/h; then
    echo '/mnt/h is not mounted; mount H: according to university guidance, or explicitly set OLYMPICS_RESULTS_DIR.' >&2
    exit 2
  fi
  OLYMPICS_RESULTS_DIR=/mnt/h/language-olympics-results
fi
mkdir -p -- "$OLYMPICS_RESULTS_DIR"
out=$(mktemp -d -- "$OLYMPICS_RESULTS_DIR/$(date -u +%Y%m%dT%H%M%SZ)-$mode-XXXXXX")
printf 'Results: %s\n' "$out"
exec python3 "$runner" "${options[@]}" --out "$out" "$@"
