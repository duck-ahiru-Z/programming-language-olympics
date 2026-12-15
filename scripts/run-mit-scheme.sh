#!/usr/bin/env bash
set -euo pipefail
exec mit-scheme --quiet --batch-mode --args "$@" --load build/championship_generated.mit.scm
