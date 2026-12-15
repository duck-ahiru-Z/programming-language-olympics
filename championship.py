#!/usr/bin/env python3
"""Championship entry point; keep pilot configuration unchanged."""
import json
import sys
import subprocess
from pathlib import Path
import runner
from src.championship_impl import EVENTS

runner.SPEC = json.loads((runner.ROOT / "src/championship.json").read_text())
runner.expected = lambda event, n: EVENTS[event](n)

if __name__ == "__main__":
    for target in ("python", "jsc", "spidermonkey", "mruby", "livescript", "fennel", "modula", "deno", "quickjs", "bash", "v", "chicken", "typescript", "coffee", "emacs-lisp", "postscript", "vb", "basic", "mit-scheme", "objc", "sml", "rust", "nim", "d", "kotlin", "csharp", "fortran", "scala", "awk", "ocaml", "pascal", "tcl", "luajit", "r", "lisp", "scheme", "clojure", "swift", "dart", "julia", "zig", "groovy", "haxe", "haskell", "fsharp", "erlang", "elixir", "ada", "racket", "forth", "octave", "crystal", "raku", "powershell", "algol", "prolog", "rexx", "cobol", "icon"):
        subprocess.run([sys.executable, str(runner.ROOT / "src/championship_codegen.py"),
                        "--target", target], check=True, cwd=runner.ROOT)
    if "--rounds" not in sys.argv:
        sys.argv.extend(["--rounds", "10"])
    raise SystemExit(runner.main())
