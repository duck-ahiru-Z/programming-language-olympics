#!/usr/bin/env python3
"""Combine compatible, disjoint language shards from one experiment."""
import argparse
import importlib.util
import json
import statistics
from collections import defaultdict
from pathlib import Path

spec = importlib.util.spec_from_file_location("reports", Path(__file__).with_name("report-results.py"))
reports = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reports)

COMPARABLE = ("host", "source_hashes", "environment_id", "division", "rounds", "timeout_s",
              "seed", "memory_limit_mib", "cgroup_enabled", "cgroup_memory_mib", "smoke",
              "events", "env_overrides")


def validate(manifests):
    if not manifests:
        raise ValueError("no shards")
    seen = set()
    for manifest in manifests:
        for key in COMPARABLE:
            if key not in manifest or manifest[key] != manifests[0].get(key):
                raise ValueError("incompatible shard setting: " + key)
        languages = set(manifest["languages"])
        if seen & languages:
            raise ValueError("duplicate runtime across shards")
        seen.update(languages)
    return seen


def rank_rows(rows, complete):
    groups = defaultdict(list)
    for row in rows:
        row["speed_rank"] = row["rss_rank"] = None
        if not complete:
            row["rank_eligible"] = False
            row["exclusion_reasons"].append("shard_set_incomplete")
        if row["rank_eligible"]:
            groups[(row["event"], row["size"])].append(row)
    for group in groups.values():
        for metric, rank in (("median_wall_ms", "speed_rank"), ("median_max_rss_kib", "rss_rank")):
            values = sorted({r[metric] for r in group if r[metric] is not None})
            for row in group:
                if row[metric] is not None:
                    row[rank] = values.index(row[metric]) + 1


def runtime_summary(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["runtime"]].append(row)
    result = []
    for runtime, group in sorted(groups.items()):
        attempts = sum(r["attempts"] for r in group)
        success = sum(r["successes"] for r in group)
        timeouts = sum(r["timeouts"] for r in group)
        builds = {r["build_ms"] for r in group if r["build_ms"] is not None}
        result.append(dict(runtime=runtime, event_size_cases=len(group), attempts=attempts,
                           successes=success, timeouts=timeouts,
                           success_rate=success/attempts if attempts else None,
                           timeout_rate=timeouts/attempts if attempts else None,
                           build_ms=next(iter(builds)) if len(builds) == 1 else None))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("shards", type=Path, nargs="+")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--plan", type=Path, help="Original experiment plan; required for cross-shard ranks")
    args = p.parse_args()
    try:
        manifests = [json.loads((s/"manifest.json").read_text()) for s in args.shards]
        validate(manifests)
        rows = [row for shard in args.shards for row in reports.collect(shard)]
        expected = {(lang, event, n) for m in manifests for lang in m["languages"]
                    for event, sizes in m["events"].items() for n in sizes}
        actual = {(r["runtime"], r["event"], r["size"]) for r in rows}
        if len(actual) != len(rows) or not actual <= expected:
            raise ValueError("duplicate or unexpected trial groups")
        plan_complete = False
        if args.plan:
            plan = json.loads(args.plan.read_text())
            planned = [frozenset(s) for s in plan["shards"]]
            supplied = [frozenset(m["languages"]) for m in manifests]
            if len(set(planned)) != len(planned) or not set(supplied) <= set(planned):
                raise ValueError("shards do not match the experiment plan")
            for m in manifests:
                for key in ("rounds", "environment_id"):
                    if m[key] != plan[key]:
                        raise ValueError("plan differs: " + key)
                if m["timeout_s"] != plan["timeout"] or set(m["events"]) != set(plan["events"]):
                    raise ValueError("plan timeout or events differ")
                registry = json.loads((reports.ROOT/"src/championship.json").read_text())["events"]
                if any(m["events"][e] != plan["sizes"].get(e, registry[e]) for e in plan["events"]):
                    raise ValueError("plan sizes differ")
            plan_complete = set(supplied) == set(planned)
        rank_rows(rows, actual == expected and plan_complete)
        reports.write_rows(rows, args.out)
        (args.out/"runtimes.json").write_text(json.dumps(runtime_summary(rows), indent=2)+"\n")
        import csv
        summary = runtime_summary(rows)
        if summary:
            with (args.out/"runtimes.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(summary[0]))
                w.writeheader()
                w.writerows(summary)
    except (OSError, ValueError, KeyError) as exc:
        p.exit(1, "shards: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
