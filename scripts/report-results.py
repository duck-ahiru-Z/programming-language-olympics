#!/usr/bin/env python3
"""Export a single experiment session. Formal ranks require current approval."""
import argparse
import csv
import hashlib
import html
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import runner


def source_matches(hashes):
    if not hashes:
        return False
    for name, digest in hashes.items():
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            return False
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return False
    return True


def collect(session):
    manifest = json.loads((session / "manifest.json").read_text())
    groups = defaultdict(list)
    for path in sorted((session / "trials").glob("*.json")):
        trial = json.loads(path.read_text())
        groups[(trial["event"], trial["size"], trial["language"])].append(trial)
    approved = runner.ranking_review(manifest.get("source_hashes", {}),
                                    manifest.get("division", "").startswith("championship"))
    matched = source_matches(manifest.get("source_hashes", {}))
    rows = []
    for (event, size, language), trials in sorted(groups.items()):
        measured = [t for t in trials if t["phase"] == "measure"]
        good = [t for t in measured if t["status"] == "ok"]
        warm = [t for t in trials if t["phase"] == "warmup"]
        reasons = list(approved.get(event, ["unknown_event"]))
        if manifest.get("ranking_review", {}).get(event) != []: reasons.append("recorded_review_not_approved")
        if not matched: reasons.append("source_hash_mismatch")
        if manifest.get("environment_id", "unspecified") == "unspecified": reasons.append("environment_id_missing")
        if manifest.get("smoke"): reasons.append("smoke_run")
        rounds = manifest["rounds"]
        if rounds < 5: reasons.append("too_few_rounds")
        if len(warm) != 1 or warm[0]["status"] != "ok": reasons.append("warmup_failed_or_missing")
        if len(measured) != rounds or {t["round"] for t in measured} != set(range(rounds)):
            reasons.append("incomplete_rounds")
        if len(good) != len(measured): reasons.append("failed_trials")
        times = [t["wall_ns"] / 1e6 for t in good]
        rss = [t["metrics"]["max_rss_kib"] for t in good if t.get("metrics")]
        peaks = [t["metrics"]["cgroup_memory_peak_bytes"] for t in good
                 if t.get("metrics") and "cgroup_memory_peak_bytes" in t["metrics"]]
        median = statistics.median(times) if times else None
        build = session / "build_logs" / (language + ".json")
        build_ns = json.loads(build.read_text()).get("wall_ns") if build.is_file() else None
        rows.append(dict(event=event, size=size, runtime=language, attempts=len(measured),
                         successes=len(good), timeouts=sum(t["status"] == "timeout" for t in measured),
                         success_rate=len(good)/len(measured) if measured else None,
                         timeout_rate=sum(t["status"] == "timeout" for t in measured)/len(measured) if measured else None,
                         median_wall_ms=median, mad_wall_ms=statistics.median(abs(t-median) for t in times) if times else None,
                         median_max_rss_kib=statistics.median(rss) if rss else None,
                         median_cgroup_peak_bytes=statistics.median(peaks) if peaks else None,
                         build_ms=build_ns/1e6 if build_ns is not None else None,
                         rank_eligible=not reasons, exclusion_reasons=reasons,
                         speed_rank=None, rss_rank=None))
    # Rank only approved participants within a single session, event and size.
    for event, size in {(r["event"], r["size"]) for r in rows}:
        group = [r for r in rows if r["event"] == event and r["size"] == size and r["rank_eligible"]]
        for metric, rank in (("median_wall_ms", "speed_rank"), ("median_max_rss_kib", "rss_rank")):
            values = sorted({r[metric] for r in group if r[metric] is not None})
            for r in group:
                if r[metric] is not None: r[rank] = values.index(r[metric]) + 1
    return rows


def charts(rows):
    """Small inline plots of observed median wall time by registered size."""
    result = ["<h2>Input size and observed median wall time</h2>"]
    for event in sorted({r["event"] for r in rows}):
        group = [r for r in rows if r["event"] == event and r["median_wall_ms"] is not None]
        if not group: continue
        xmax = max(r["size"] for r in group) or 1
        ymax = max(r["median_wall_ms"] for r in group) or 1
        result.append("<h3>" + html.escape(event) + "</h3>")
        result.append('<svg viewBox="0 0 640 240" width="640" role="img" aria-label="Observed wall time">')
        result.append('<path d="M 50 10 V 205 H 620" fill="none" stroke="black"/>')
        for index, runtime in enumerate(sorted({r["runtime"] for r in group})):
            points = sorted((r["size"], r["median_wall_ms"]) for r in group if r["runtime"] == runtime)
            coords = " ".join(f"{50+560*x/xmax:.2f},{205-190*y/ymax:.2f}" for x,y in points)
            color = f"hsl({index*137%360},65%,38%)"
            result.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="2" fill="none"/>')
            for x,y in points:
                result.append(f'<circle cx="{50+560*x/xmax:.2f}" cy="{205-190*y/ymax:.2f}" r="3" fill="{color}"/>')
        result.append(f'<text x="50" y="230">0</text><text x="550" y="230">n={xmax}</text>')
        result.append(f'<text x="2" y="18">{ymax:.1f} ms</text></svg>')
        result.append("<p>" + " · ".join(
            f'<span style="color:hsl({i*137%360},65%,38%)">{html.escape(name)}</span>'
            for i,name in enumerate(sorted({r["runtime"] for r in group}))) + "</p>")
    return result


def write(session, out):
    rows = collect(session)
    if out.exists(): raise ValueError("output directory must be new")
    out.mkdir(parents=True)
    (out / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if rows:
        with (out / "results.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            for row in rows: w.writerow({**row, "exclusion_reasons": json.dumps(row["exclusion_reasons"])})
    columns = list(rows[0]) if rows else []
    escape = lambda x: html.escape("" if x is None else str(x))
    page = ["<!doctype html><meta charset=utf-8><title>Olympics results</title>",
            "<h1>Experiment results</h1><p>Ranks appear only for approved, complete formal sessions. "
            "RSS is GNU time process high-water, not total tree memory. No CI performance data.</p>",
            "<table border=1><thead><tr>" + "".join("<th>"+escape(c)+"</th>" for c in columns) + "</tr></thead><tbody>"]
    for row in rows:
        page.append("<tr>" + "".join("<td>"+escape(row[c])+"</td>" for c in columns) + "</tr>")
    page.append("</tbody></table>")
    page.extend(charts(rows))
    (out / "results.html").write_text("\n".join(page), encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("session", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    try: write(a.session, a.out)
    except (OSError, ValueError, KeyError) as exc: p.exit(1, str(exc) + "\n")


if __name__ == "__main__":
    main()
