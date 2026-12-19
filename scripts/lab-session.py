#!/usr/bin/env python3
"""Start, stop and resume a sequential championship session on Linux."""
import argparse
import fcntl
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def status(session):
    plan = json.loads((session / "plan.json").read_text(encoding="utf-8"))
    spec = json.loads((ROOT / "src/championship.json").read_text(encoding="utf-8"))
    cases = sum(len(plan["sizes"].get(e, spec["events"][e])) for e in plan["events"])
    total = sum(map(len, plan["shards"])) * cases * (plan["rounds"] + 1)
    done = sum(1 for _ in (session / "results").glob("shard-*/trials/*.json"))
    print(f"Saved trials: {done}/{total} (including warmups)")
    if (session / "STOP").exists():
        print("Stop requested. Use resume to continue.")
    elif done == total:
        print("All planned trial records are saved; inspect summaries for failures.")
    else:
        print("Use stop to request a pause, or resume after the running process exits.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("start", "resume", "stop", "status"):
        sub = commands.add_parser(name)
        sub.add_argument("session", type=Path)
        if name == "start":
            sub.add_argument("plan", type=Path)
    args = parser.parse_args()
    session = args.session.resolve()
    try:
        if args.command == "start":
            # Validate JSON before creating the session directory.
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
            if plan.get("schema") != 1:
                raise ValueError("unsupported plan")
            session.mkdir(parents=True, exist_ok=False)
            shutil.copyfile(args.plan, session / "plan.json")
        if not (session / "plan.json").is_file():
            raise ValueError("session plan not found")
        if args.command == "status":
            status(session)
            return 0
        if args.command == "stop":
            (session / "STOP").touch()
            print("Stop requested. The current build or trial may finish first.")
            return 0
        with (session / ".session.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("session already running") from None
            if args.command == "resume":
                (session / "STOP").unlink(missing_ok=True)
            command = [sys.executable, str(ROOT / "scripts/plan-experiment.py"), "run",
                       "--plan", str(session / "plan.json"), "--results", str(session / "results"),
                       "--all", "--stop-file", str(session / "STOP")]
            result = subprocess.run(command, cwd=ROOT)
            if (session / "STOP").exists():
                print("Stop requested. Run resume after this process exits.")
            return result.returncode
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, "session: " + str(exc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
