#!/usr/bin/env python3
"""Check every registered size against independent mathematical references."""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import json
from src.extended_oracle import full_reference
from src.championship_impl import EVENTS


def main():
    spec = json.loads((ROOT / "src/championship.json").read_text())
    if set(EVENTS) != set(spec["events"]):
        raise SystemExit("event registry mismatch")
    count = 0
    for event, sizes in spec["events"].items():
        start = time.monotonic()
        for n in sizes:
            expected = full_reference(event, n)
            actual = EVENTS[event](n)
            if expected != actual:
                raise SystemExit(f"Mismatch {event}/{n}: oracle={expected}, implementation={actual}")
            count += 1
        print(f"PASS {event} ({len(sizes)} sizes, {time.monotonic()-start:.2f}s)", flush=True)
    print(f"PASS {count} registered cases across {len(EVENTS)} events")


if __name__ == "__main__":
    main()
