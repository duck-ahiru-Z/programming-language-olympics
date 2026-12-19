#!/usr/bin/env bash
set -euo pipefail
mkdir -p build/gleam-project/src
printf 'name = "championship"\nversion = "1.0.0"\ntarget = "erlang"\n' > build/gleam-project/gleam.toml
cp build/championship_generated.gleam build/gleam-project/src/championship.gleam
cd build/gleam-project
gleam build
