#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
if [[ ${1:-} == --install ]]; then
  if [[ ${OLYMPICS_ALLOW_APT_INSTALL:-} != YES ]]; then
    echo 'Installation requires explicit university permission.' >&2; exit 2
  fi
  sudo apt-get update
  sudo apt-get install --no-install-recommends -y libjavascriptcoregtk-bin libmozjs-115-dev mruby gccgo-13 pcc gm2-13 lua5.4 nodejs npm cmake g++ git ghostscript emacs-nox coffeescript node-typescript chicken-bin jruby yabasic mit-scheme libobjc-13-dev gobjc polyml ecl abcl algol68g swi-prolog-nox regina-rexx gnucobol icont iconx rakudo flang-18 gforth octave crystal ldc busybox gnat racket lua5.1 lua5.2 erlang-base elixir ghc groovy haxe neko python3 gcc g++ clang rustc nim gdc kotlin mono-mcs mono-runtime gfortran scala gawk mawk ocaml fp-compiler tcc luajit tcl r-base-core sbcl clisp guile-3.0 chezscheme clojure nodejs openjdk-17-jdk-headless golang-go time util-linux pypy3 ruby php-cli perl lua5.4 lua5.3
fi
python3 - <<'PY'
import json, shutil
for name, lang in json.load(open("src/championship.json"))["languages"].items():
    commands = [lang["run"][0]] if "build" not in lang else [lang["build"][0]]
    commands += [v[0] for v in lang["versions"]]
    print(name, "available" if all(shutil.which(c) for c in commands) else "missing")
PY
