#!/usr/bin/env bash
set -euo pipefail
exec erl +S 1:1 +A 1 -noshell -pa build/gleam-project/build/dev/erlang/championship/ebin -eval 'championship:main(), halt().' -extra "$@"
