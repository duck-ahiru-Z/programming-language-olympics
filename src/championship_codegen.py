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


def rust_expression(text):
    text = text.replace("&&", "&&").replace("||", "||")
    text = re.sub(r"\bdiv\(", "divi(", text)
    out = []
    i = 0
    while i < len(text):
        m = re.match(r"[A-Za-z_]\w*", text[i:])
        if not m:
            out.append(text[i]); i += 1; continue
        name = m.group(0)
        i += len(name)
        if i < len(text) and text[i] == "[":
            start = i + 1
            depth = 1
            j = start
            while j < len(text) and depth:
                if text[j] == "[": depth += 1
                elif text[j] == "]": depth -= 1
                j += 1
            if depth:
                raise ValueError("unclosed array index: " + text)
            inner = rust_expression(text[start:j-1])
            out.append(f"{name}[({inner}) as usize]")
            i = j
        else:
            out.append(name)
    return "".join(out)

def render_rust():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["use std::env;", "fn divi(a: i32, b: i32) -> i32 { a / b }", ""]
    for item in algorithms:
        lines.append(f'fn e_{item["id"]}(n: i32) -> i32 {{')
        indent = 1
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line: continue
            if line == "end":
                indent -= 1
                if indent < 1: raise ValueError(f'{item["id"]}: unmatched end')
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                indent -= 1
                lines.append("    " * indent + "} else {")
                indent += 1
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                kind, name, size = match.groups()
                elem = "u8" if kind == "byte" else "i32"
                zero = "0u8" if kind == "byte" else "0i32"
                code = f"let mut {name}: Vec<{elem}> = vec![{zero}; ({rust_expression(size)}) as usize];"
            else:
                match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if match:
                    var, start, stop = match.groups()
                    code = f"for {var} in (({rust_expression(start)}) as i32)..(({rust_expression(stop)}) as i32) {{"
                    lines.append("    " * indent + code); indent += 1; continue
                match = re.fullmatch(r"(if|while)\s+(.+)", line)
                if match:
                    keyword, condition = match.groups()
                    lines.append("    " * indent + f"{keyword} {rust_expression(condition)} {{")
                    indent += 1; continue
                if line.startswith("let "):
                    name, value = line[4:].split("=", 1)
                    code = f"let mut {name.strip()}: i32 = {rust_expression(value.strip())};"
                else:
                    code = rust_expression(line) + ";"
            lines.append("    " * indent + code)
        if indent != 1: raise ValueError(f'{item["id"]}: unclosed block')
        lines.append("}")
        lines.append("")
    lines.extend(["fn main() {",
        "    let args: Vec<String> = env::args().collect();",
        "    let event = args.get(1).expect(\"event argument\").as_str();",
        "    let n = args.get(2).expect(\"size argument\").parse::<i32>().unwrap();",
        "    let result: i32 = match event {"])
    lines.extend([f'        "{x["id"]}" => e_{x["id"]}(n),' for x in algorithms])
    lines.extend(['        _ => panic!("unknown event"),',
        "    };", '    println!("{}", result);', "}", ""])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=("python", "rust"), default="python")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    default_output = ROOT / "build" / ("championship_generated.py" if args.target == "python" else "championship_generated.rs")
    output = args.output or default_output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render() if args.target == "python" else render_rust(), encoding="utf-8")
    print(f"Generated {len(json.loads(DSL_PATH.read_text()))} events for {args.target}: {output}")
if __name__ == "__main__":
    main()
