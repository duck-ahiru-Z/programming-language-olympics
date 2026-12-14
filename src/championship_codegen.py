#!/usr/bin/env python3
"""Render the championship event DSL to a standalone Python implementation."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DSL_PATH = ROOT / "src" / "championship_algorithms.json"
SPEC_PATH = ROOT / "src" / "championship.json"

def expression(text):
    text = text.replace("&&", " and ").replace("||", " or ")
    return re.sub(r"\bdiv\(", "divi(", text)

def render():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if len(algorithms) != len(spec["events"]):
        raise ValueError("DSL event count differs from the event registry")
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = [
        '"""Generated from championship_algorithms.json; do not edit by hand."""',
        "import sys",
        "def divi(a, b): return a // b",
        "",
    ]
    for item in algorithms:
        lines.append(f'def e_{item["id"]}(n):')
        indent = 1
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                indent -= 1
                if indent < 1:
                    raise ValueError(f'{item["id"]}: unmatched end')
                continue
            if line == "else":
                indent -= 1
                lines.append("    " * indent + "else:")
                indent += 1
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                code = f"{name} = [0] * ({expression(size)})"
            else:
                match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if match:
                    var, start, stop = match.groups()
                    code = f"for {var} in range({expression(start)}, {expression(stop)}):"
                    lines.append("    " * indent + code)
                    indent += 1
                    continue
                match = re.fullmatch(r"(if|while)\s+(.+)", line)
                if match:
                    keyword, condition = match.groups()
                    code = f"{keyword} {expression(condition)}:"
                    lines.append("    " * indent + code)
                    indent += 1
                    continue
                if line.startswith("let "):
                    line = line[4:]
                code = expression(line)
            lines.append("    " * indent + code)
        if indent != 1:
            raise ValueError(f'{item["id"]}: unclosed block')
        lines.append("")
    lines.extend([
        "EVENTS = {",
        *[f'    {item["id"]!r}: e_{item["id"]},' for item in algorithms],
        "}",
        'if __name__ == "__main__":',
        "    print(EVENTS[sys.argv[1]](int(sys.argv[2])))",
        "",
    ])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "championship_generated.py")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(), encoding="utf-8")
    print(f"Generated {len(json.loads(DSL_PATH.read_text()))} events: {args.output}")
if __name__ == "__main__":
    main()
