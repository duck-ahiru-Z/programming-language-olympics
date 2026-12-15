#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 && $1 =~ ^[a-z0-9_]+$ && $2 =~ ^[0-9]+$ ]] || exit 2
exec gs -q -dNODISPLAY -dBATCH -dNOPAUSE -dSAFER -f build/championship_generated.ps -c "($1) $2 main"
