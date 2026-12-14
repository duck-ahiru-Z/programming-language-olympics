#!/usr/bin/env python3
"""Compile available participants and compare every registered case to CPython."""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "src/championship.json").read_text())
def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=120)
def main():
    (ROOT / "build").mkdir(exist_ok=True)
    generated = run([sys.executable, "src/championship_codegen.py"])
    if generated.returncode:
        print(generated.stderr); return 1
    passed, failed, skipped = [], [], []
    for name, cfg in SPEC["languages"].items():
        build = cfg.get("build")
        if build:
            if not shutil.which(build[0]):
                skipped.append((name, "missing " + build[0])); continue
            p = run(build)
            if p.returncode:
                failed.append((name, "compile", p.stderr[-2000:])); continue
        command = cfg["run"]
        if command[0].startswith("./"):
            if not (ROOT / command[0][2:]).is_file():
                failed.append((name, "compiled output missing", "")); continue
        elif not shutil.which(command[0]):
            skipped.append((name, "missing " + command[0])); continue
        issue = None
        for event, sizes in SPEC["events"].items():
            for n in sizes:
                ref = run([sys.executable, "build/championship_generated.py", event, str(n)])
                checked_in = run([sys.executable, "src/championship_impl.py", event, str(n)])
                got = run([*command, event, str(n)])
                if ref.returncode or checked_in.returncode or got.returncode or got.stdout != ref.stdout or checked_in.stdout != ref.stdout:
                    issue = (event, n, got.stderr[-1000:] or got.stdout[-1000:]); break
            if issue: break
        if issue:
            failed.append((name, *issue)); print(f"FAIL {name}: {issue[0]}/{issue[1]}")
        else:
            passed.append(name); print(f"PASS {name}: all {len(SPEC['events'])} events and registered sizes")
    print(f"Behavior-verified: {len(passed)}; failed: {len(failed)}; skipped: {len(skipped)}")
    if skipped:
        for row in skipped: print("SKIP", *row)
    if failed:
        for row in failed: print("DETAIL", *row)
        return 1
    return 0
if __name__ == "__main__": raise SystemExit(main())
