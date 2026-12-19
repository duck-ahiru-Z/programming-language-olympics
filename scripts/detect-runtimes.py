#!/usr/bin/env python3
"""Detect participant commands without installing anything."""
import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--probe", action="store_true", help="run registered version commands")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    spec = json.loads((ROOT / "src/championship.json").read_text())
    rows = []
    for name, cfg in spec["languages"].items():
        commands = [v[0] for v in cfg["versions"]]
        if cfg.get("build"):
            commands.append(cfg["build"][0])
        present = all(shutil.which(cmd) for cmd in commands)
        row = dict(runtime=name, commands_present=present, missing=sorted(
            {cmd for cmd in commands if not shutil.which(cmd)}))
        if args.probe and present:
            versions = []
            for command in cfg["versions"]:
                try:
                    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                            timeout=15, env={"PATH":os.environ.get("PATH", "/usr/bin:/bin"),
                                                             "LC_ALL":"C", "HOME":str(Path.home())})
                    text = (result.stdout + result.stderr).strip().splitlines()
                    line = text[0][:200] if text else ""
                    line = re.sub(r"/(?:home|Users|root)/[^\s]+", "<path>", line)
                    versions.append(dict(returncode=result.returncode, first_line=line))
                except (OSError, subprocess.TimeoutExpired):
                    versions.append(dict(returncode=None, first_line="probe failed"))
            row["versions"] = versions
        rows.append(row)
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            print(row["runtime"], "commands found" if row["commands_present"] else "missing " + ",".join(row["missing"]))
    # Presence is not proof of successful compilation or correctness.


if __name__ == "__main__":
    main()
