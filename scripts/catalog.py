#!/usr/bin/env python3
"""Report declared coverage separately from hash-matched behavior evidence."""
import argparse, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def hashes(spec, entries):
    paths={ROOT/"scripts/fetch-toolchain.py",ROOT/"src/toolchain-recipes.json",ROOT/"runner.py",ROOT/"scripts/toolchains.py",ROOT/"scripts/vm-setup.sh",ROOT/"scripts/detect-runtimes.py",ROOT/"scripts/checkpoint.py",ROOT/"scripts/plan-experiment.py",ROOT/"scripts/report-results.py",ROOT/"src/extended_oracle.py",ROOT/"scripts/update-coverage.py",ROOT/"scripts/build-gleam.sh",ROOT/"scripts/run-gleam.sh",ROOT/"src/championship.json",ROOT/"src/championship_manifest.json",
           ROOT/"src/championship_algorithms.json",ROOT/"src/oracle_vectors.json",
           ROOT/"src/championship_codegen.py",ROOT/"src/championship_impl.py",
           ROOT/"scripts/check-championship.py",ROOT/"scripts/build-flang.py",ROOT/"src/champ-fsharp.fsproj",ROOT/"src/champ-csharp-dotnet.csproj",ROOT/"src/champ-vb.vbproj",ROOT/"scripts/build-objc.sh",ROOT/"scripts/run-mit-scheme.sh",ROOT/"scripts/build-objc.sh",ROOT/"scripts/build-objc-gcc.sh",ROOT/"scripts/run-postscript.sh",ROOT/"scripts/build-fennel.py",ROOT/"scripts/build-chibicc.sh",ROOT/"src/independent_oracle.py",ROOT/"src/ranking_policy.json"}
    paths.update(ROOT/x["source"] for x in entries)
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths) if p.is_file()}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--json",action="store_true")
    a=p.parse_args()
    spec=json.loads((ROOT/"src/championship.json").read_text())
    data=json.loads((ROOT/"src/championship_manifest.json").read_text())
    event_ids=set(spec["events"])
    items=data["implementations"]
    evidence_path=ROOT/"build"/"verification.json"
    evidence=json.loads(evidence_path.read_text()) if evidence_path.is_file() else None
    valid=bool(evidence and evidence.get("source_hashes")==hashes(spec,items))
    passed=set(evidence.get("passed_runtimes",[])) if valid else set()
    rows=[]
    for item in items:
        exists=(ROOT/item["source"]).is_file()
        verified=item["id"] in passed and exists
        rows.append({"id":item["id"],"language":item["language"],"source_exists":exists,
          "implemented_event_count":len(event_ids & set(item["events"])) if exists else 0,
          "verified_event_count":evidence.get("verified_event_count",0) if verified else 0,
          "verification_status":"passed_behavior_check" if verified else "unverified"})
    result={"event_count":len(event_ids),"distinct_language_count":len({x["language"] for x in items}),
            "runtime_entry_count":len(rows),"verified_runtime_count":sum(x["verification_status"]=="passed_behavior_check" for x in rows),
            "verification_evidence_current":valid,"implementations":rows}
    if a.json: print(json.dumps(result,indent=2))
    else:
        print(f'{result["event_count"]} events; {result["distinct_language_count"]} languages; '
              f'{result["runtime_entry_count"]} runtimes; {result["verified_runtime_count"]} behavior-verified')
        if not valid: print("Verification evidence is absent or stale.")
        for x in rows: print(f'{x["id"]}: {x["implemented_event_count"]}/{len(event_ids)} declared; '
                             f'{x["verified_event_count"]} verified; {x["verification_status"]}')
    if any(not x["source_exists"] for x in rows): return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
