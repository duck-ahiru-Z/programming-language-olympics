#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
if (( $# < 2 )); then
  echo 'Usage: bash scripts/vm-setup.sh MANIFEST PACKAGE [PACKAGE ...]' >&2
  exit 2
fi
manifest=$1
shift
for tool in python3 taskset; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
[[ -x /usr/bin/time ]] || { echo 'GNU time required' >&2; exit 1; }
args=()
for package in "$@"; do args+=(--package "$package"); done
python3 scripts/toolchains.py install --manifest "$manifest" "${args[@]}"
python3 scripts/toolchains.py status --manifest "$manifest"
