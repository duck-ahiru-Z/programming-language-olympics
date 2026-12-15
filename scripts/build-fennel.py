#!/usr/bin/env python3
"""Compile the generated Fennel source using an installed Fennel compiler."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
output = root / "build/championship_fennel.lua"
with output.open("w", encoding="utf-8") as stream:
    subprocess.run(["fennel", "--compile", "build/championship_generated.fnl"],
                   cwd=root, stdout=stream, check=True)
