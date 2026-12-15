#!/usr/bin/env bash
set -euo pipefail
gcc -std=c11 -x objective-c -O2 build/championship_generated_objc.m -lobjc -o build/champ-objc-gcc
