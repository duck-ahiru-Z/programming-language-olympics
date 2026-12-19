#!/usr/bin/env bash
set -euo pipefail
compiler=$(command -v chibicc) || { echo 'chibicc is missing' >&2; exit 2; }
"$compiler" -o build/champ-chibicc src/championship.c
