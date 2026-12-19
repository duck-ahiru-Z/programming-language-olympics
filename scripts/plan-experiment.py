#!/usr/bin/env python3
"""Create and execute sequential, resumable language shards."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "src/championship.json").read_text())


def create(args):
    if args.output.exists():
        raise ValueError("plan already exists")
    if args.per_shard < 1 or args.per_shard > 200:
        raise ValueError("per-shard must be 1..200")
    languages = args.languages or list(SPEC["languages"])
    events = args.events or list(SPEC["events"])
    if len(set(languages)) != len(languages) or not set(languages) <= SPEC["languages"].keys():
        raise ValueError("invalid languages")
    if len(set(events)) != len(events) or not set(events) <= SPEC["events"].keys():
        raise ValueError("invalid events")
    if args.rounds < 1 or args.rounds > 30 or not 0 < args.timeout <= 120:
        raise ValueError("invalid rounds or timeout")
    if not 60 <= args.max_runtime <= 604800:
        raise ValueError("invalid runtime cap")
    selections = {}
    for raw in args.sizes:
        event, values = raw.split("=", 1)
        sizes = [int(n) for n in values.split(",")]
        if event not in events or event in selections or len(set(sizes)) != len(sizes) or not set(sizes) <= set(SPEC["events"][event]):
            raise ValueError("invalid size selection")
        selections[event] = sizes
    shards = [languages[i:i+args.per_shard] for i in range(0, len(languages), args.per_shard)]
    plan = dict(schema=1, shards=shards, events=events, sizes=selections, rounds=args.rounds,
                timeout=args.timeout, max_runtime=args.max_runtime, environment_id=args.environment_id)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
        f.write("\n")
    describe(plan)


def describe(plan):
    sizes = sum(len(plan["sizes"].get(e, SPEC["events"][e])) for e in plan["events"])
    print(f'{len(plan["shards"])} shards; {sum(map(len, plan["shards"]))} runtimes; '
          f'{sizes} event-size cases; {plan["rounds"]} rounds plus warmup.')
    print(f'Runtime cap per shard: {plan["max_runtime"]}s. Estimates appear before each run.')


def run(args):
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    if plan.get("schema") != 1:
        raise ValueError("unsupported plan")
    describe(plan)
    indexes = range(len(plan["shards"])) if args.all else [args.shard]
    for i in indexes:
        if args.stop_file and args.stop_file.exists():
            print("Stop requested; resume with the same plan and results directory.", flush=True)
            return
        if i is None or not 0 <= i < len(plan["shards"]):
            raise ValueError("invalid shard")
        out = args.results / f"shard-{i:03d}"
        cmd = [sys.executable, str(ROOT / "championship.py"), "--out", str(out),
               "--rounds", str(plan["rounds"]), "--timeout", str(plan["timeout"]),
               "--max-runtime", str(plan["max_runtime"]), "--environment-id", plan["environment_id"],
               "--languages", *plan["shards"][i], "--events", *plan["events"]]
        for event, sizes in plan["sizes"].items():
            cmd += ["--sizes", event + "=" + ",".join(map(str, sizes))]
        if args.stop_file:
            cmd += ["--stop-file", str(args.stop_file.resolve())]
        if args.estimate_from:
            cmd += ["--estimate-from", str(args.estimate_from.resolve())]
        if args.memory_mib:
            cmd += ["--memory-mib", str(args.memory_mib)]
        if args.cgroup_root:
            cmd += ["--cgroup-root", str(args.cgroup_root.resolve())]
        if args.cgroup_memory_mib:
            cmd += ["--cgroup-memory-mib", str(args.cgroup_memory_mib)]
        if (out / "manifest.json").exists():
            cmd += ["--resume"]
        print("Running shard", i, flush=True)
        subprocess.run(cmd, cwd=ROOT, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    c = sub.add_parser("create")
    c.add_argument("--output", type=Path, required=True)
    c.add_argument("--languages", nargs="+")
    c.add_argument("--events", nargs="+")
    c.add_argument("--sizes", action="append", default=[])
    c.add_argument("--per-shard", type=int, default=5)
    c.add_argument("--rounds", type=int, default=5)
    c.add_argument("--timeout", type=float, default=15)
    c.add_argument("--max-runtime", type=float, default=43200)
    c.add_argument("--environment-id", required=True)
    r = sub.add_parser("run")
    r.add_argument("--plan", type=Path, required=True)
    r.add_argument("--results", type=Path, required=True)
    choice = r.add_mutually_exclusive_group(required=True)
    choice.add_argument("--shard", type=int)
    choice.add_argument("--all", action="store_true")
    r.add_argument("--stop-file", type=Path)
    r.add_argument("--estimate-from", type=Path)
    r.add_argument("--memory-mib", type=int)
    r.add_argument("--cgroup-root", type=Path)
    r.add_argument("--cgroup-memory-mib", type=int)
    a = p.parse_args()
    try:
        create(a) if a.command == "create" else run(a)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        p.exit(1, "plan: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
