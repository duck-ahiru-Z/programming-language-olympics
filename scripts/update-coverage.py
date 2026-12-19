#!/usr/bin/env python3
"""Generate the declared coverage table; verification requires separate CI evidence."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/coverage.md"


def render():
    spec = json.loads((ROOT / "src/championship.json").read_text())
    entries = json.loads((ROOT / "src/championship_manifest.json").read_text())["implementations"]
    events = set(spec["events"])
    languages = {entry["language"] for entry in entries}
    lines = ["# 参加状況", "",
             f"登録言語 {len(languages)} / 処理系 {len(entries)} / 競技 {len(events)}", "",
             "登録数は実装宣言の集計です。正解照合の証拠は `python3 scripts/catalog.py` で確認してください。", "",
             "| 言語 | 処理系 | 登録競技 |", "| --- | --- | ---: |"]
    for entry in sorted(entries, key=lambda x: (x["language"].lower(), x["id"])):
        count = len(events & set(entry["events"])) if (ROOT / entry["source"]).is_file() else 0
        lines.append(f'| {entry["language"]} | {entry["id"]} | {count}/{len(events)} |')
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = render()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
            raise SystemExit("Coverage table is stale; run python3 scripts/update-coverage.py")
    else:
        OUTPUT.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
