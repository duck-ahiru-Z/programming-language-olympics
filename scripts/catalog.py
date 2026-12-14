#!/usr/bin/env python3
"""Report registered source coverage without pretending it has been executed."""
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(); p.add_argument("--json", action="store_true"); a=p.parse_args()
    spec=json.loads((ROOT/"src/championship.json").read_text())
    catalog=json.loads((ROOT/"src/championship_manifest.json").read_text())
    events=set(spec["events"]); langs={x["language"] for x in catalog["implementations"]}
    rows=[]
    for x in catalog["implementations"]:
        exists=(ROOT/x["source"]).is_file()
        rows.append({"id":x["id"],"language":x["language"],"source_exists":exists,
          "implemented_event_count":len(events & set(x["events"])) if exists else 0,
          "verified_event_count":0,"verification_status":"unverified"})
    result={"events":len(events),"distinct_languages":len(langs),"runtime_entries":len(rows),
            "verified_runtimes":0,"implementations":rows}
    if a.json: print(json.dumps(result,indent=2))
    else:
        print(f'{result["events"]} events; {result["distinct_languages"]} languages; '
              f'{result["runtime_entries"]} registered runtime entries; 0 verified')
        for x in rows: print(f'{x["id"]}: {x["implemented_event_count"]}/{len(events)} declared; unverified')
    if any(not x["source_exists"] for x in rows): return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
