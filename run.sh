#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
mode=${1:-smoke}
if (( $# > 0 )); then shift; fi
runner=runner.py
resume=false
custom_out=""
passed_args=()
while (( $# > 0 )); do
  case "$1" in
    --resume) resume=true; shift ;;
    --out)
      (( $# >= 2 )) || { echo '--out needs a path' >&2; exit 2; }
      custom_out=$2; shift 2 ;;
    --out=*) custom_out=${1#*=}; shift ;;
    *) passed_args+=("$1"); shift ;;
  esac
done
case "$mode" in
  smoke) options=(--smoke --rounds 1);;
  pilot) options=(--rounds 5);;
  championship-check) options=();;
  championship) runner=championship.py; options=(--rounds 10);;
  *) echo 'Usage: bash run.sh [smoke|pilot|championship-check|championship] [--languages ...] [--events ...] [--rounds N] [--timeout SEC] [--max-runtime SEC]' >&2; exit 2;;
esac
if [[ "$mode" == "championship-check" ]]; then
  exec python3 scripts/check-championship.py
fi
if [[ -z ${OLYMPICS_RESULTS_DIR:-} ]]; then
  if ! mountpoint -q /mnt/h; then
    echo '/mnt/h is not mounted; mount H: according to university guidance, or explicitly set OLYMPICS_RESULTS_DIR.' >&2
    exit 2
  fi
  OLYMPICS_RESULTS_DIR=/mnt/h/language-olympics-results
fi
mkdir -p -- "$OLYMPICS_RESULTS_DIR"
results_root=$(realpath -m -- "$OLYMPICS_RESULTS_DIR")
if $resume; then
  [[ -n "$custom_out" ]] || { echo '--resume requires --out PATH from an earlier run' >&2; exit 2; }
  out=$(realpath -m -- "$custom_out")
  [[ -d "$out" ]] || { echo 'resume output directory does not exist' >&2; exit 2; }
else
  if [[ -n "$custom_out" ]]; then
    out=$(realpath -m -- "$custom_out")
    mkdir -p -- "$out"
  else
    out=$(mktemp -d -- "$results_root/$(date -u +%Y%m%dT%H%M%SZ)-$mode-XXXXXX")
  fi
fi
case "$out/" in "$results_root/"*) ;; *) echo 'Output must remain under OLYMPICS_RESULTS_DIR' >&2; exit 2;; esac
printf 'Results: %s\n' "$out"
resume_args=()
if $resume; then resume_args=(--resume); fi
exec python3 "$runner" "${options[@]}" "${resume_args[@]}" --out "$out" "${passed_args[@]}"
