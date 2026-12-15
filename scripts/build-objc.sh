#!/usr/bin/env bash
set -euo pipefail
lib="$(gcc -print-file-name=libobjc.so)"
[[ -f "$lib" ]] || { echo 'GNU Objective-C runtime development library not found' >&2; exit 1; }
clang -x objective-c -O2 build/championship_generated_objc.m -L"$(dirname "$lib")" -lobjc -o build/champ-objc
