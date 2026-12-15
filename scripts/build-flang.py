#!/usr/bin/env python3
"""Build Flang in its own directory so compiler module files never collide."""
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
work = root / "build" / "flang"
work.mkdir(parents=True, exist_ok=True)
subprocess.run([
    "flang-new-18", "-O2", str(root / "build/championship_generated.f90"),
    "-o", str(root / "build/champ-flang"),
], cwd=work, check=True)
