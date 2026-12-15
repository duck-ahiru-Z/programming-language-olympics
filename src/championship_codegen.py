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


def simple_div_expression(text, target):
    """Translate nested DSL div(a, b) calls without splitting inside indexes."""
    out = []
    i = 0
    while i < len(text):
        match = re.match(r"div\s*\(", text[i:])
        if not match or (i > 0 and (text[i - 1].isalnum() or text[i - 1] == "_")):
            out.append(text[i])
            i += 1
            continue

        open_paren = i + match.end() - 1
        depth = 1
        comma = None
        j = open_paren + 1
        while j < len(text) and depth:
            char = text[j]
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char == "," and depth == 1 and comma is None:
                comma = j
            j += 1
        if depth or comma is None:
            raise ValueError("malformed div expression: " + text)

        left = simple_div_expression(text[open_paren + 1:comma].strip(), target)
        right = simple_div_expression(text[comma + 1:j - 1].strip(), target)
        out.append(target(left, right))
        i = j
    return "".join(out)

def nim_expression(text):
    text = text.replace("&&", " and ").replace("||", " or ").replace("%", " mod ")
    return simple_div_expression(text, lambda a,b: f"(({a}) div ({b}))")

def render_nim():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["import os, strutils", "proc divi(a, b: int): int = a div b", ""]
    for item in algorithms:
        lines.append(f'proc e_{item["id"]}(n: int): int =')
        indent = 1
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line: continue
            if line == "end":
                indent -= 1
                if indent < 1: raise ValueError(f'{item["id"]}: unmatched end')
                continue
            if line == "else":
                indent -= 1
                lines.append("  " * indent + "else:")
                indent += 1
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                kind, name, size = match.groups()
                typ = "uint8" if kind == "byte" else "int"
                code = f"var {name} = newSeq[{typ}]({nim_expression(size)})"
            else:
                match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if match:
                    var, start, stop = match.groups()
                    lines.append("  " * indent + f"for {var} in {nim_expression(start)} ..< {nim_expression(stop)}:")
                    indent += 1
                    continue
                match = re.fullmatch(r"(if|while)\s+(.+)", line)
                if match:
                    keyword, condition = match.groups()
                    lines.append("  " * indent + f"{keyword} {nim_expression(condition)}:")
                    indent += 1
                    continue
                if line.startswith("let "):
                    name, value = line[4:].split("=",1)
                    code = f"var {name.strip()} = {nim_expression(value.strip())}"
                else:
                    code = nim_expression(line)
            lines.append("  " * indent + code)
        if indent != 1: raise ValueError(f'{item["id"]}: unclosed block')
        lines.append("")
    lines.extend(["let args = commandLineParams()", "let event = args[0]", "let n = parseInt(args[1])", "case event"])
    lines.extend([f'of "{x["id"]}": echo e_{x["id"]}(n)' for x in algorithms])
    lines.extend(['else: quit(1)', ""])
    return "\n".join(lines)

def d_expression(text):
    return simple_div_expression(text, lambda a,b: f"(({a}) / ({b}))")

def render_d():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ['import std.stdio : writeln;', 'import std.conv : to;', ""]
    for item in algorithms:
        lines.append(f'int e_{item["id"]}(int n) {{')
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
                typ = "ubyte" if kind == "byte" else "int"
                code = f"{typ}[] {name} = new {typ}[{d_expression(size)}];"
            else:
                match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if match:
                    var, start, stop = match.groups()
                    lines.append("    " * indent + f"for (int {var} = {d_expression(start)}; {var} < {d_expression(stop)}; ++{var}) {{")
                    indent += 1
                    continue
                match = re.fullmatch(r"(if|while)\s+(.+)", line)
                if match:
                    keyword, condition = match.groups()
                    lines.append("    " * indent + f"{keyword} ({d_expression(condition)}) {{")
                    indent += 1
                    continue
                if line.startswith("let "):
                    name, value = line[4:].split("=",1)
                    code = f"auto {name.strip()} = {d_expression(value.strip())};"
                else:
                    code = d_expression(line) + ";"
            lines.append("    " * indent + code)
        if indent != 1: raise ValueError(f'{item["id"]}: unclosed block')
        lines.extend(["    return 0;", "}", ""])
    lines.extend(["void main(string[] args) {", "    string event = args[1];", "    int n = to!int(args[2]);", "    int result;", "    switch (event) {"])
    lines.extend([f'        case "{x["id"]}": result = e_{x["id"]}(n); break;' for x in algorithms])
    lines.extend(['        default: throw new Exception("unknown event");', "    }", "    writeln(result);", "}", ""])
    return "\n".join(lines)


def managed_expression(text, target):
    value = simple_div_expression(text, lambda a, b: f"(({a}) / ({b}))")
    if target == "csharp":
        value = re.sub(r"\bbase\b", "@base", value)
    return value

def render_managed(target):
    if target not in ("kotlin", "csharp"):
        raise ValueError("unknown managed target")
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    kotlin = target == "kotlin"
    expr = lambda value: managed_expression(value, target)
    lines = [] if kotlin else ["using System;", "class Championship {"]

    for item in algorithms:
        name = item["id"]
        lines.append(f"fun e_{name}(n: Int): Int {{" if kotlin
                     else f"static int e_{name}(int n) {{")
        indent = 1
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                indent -= 1
                if indent < 1:
                    raise ValueError(f"{name}: unmatched end")
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                indent -= 1
                lines.append("    " * indent + "} else {")
                indent += 1
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, var, size = match.groups()
                # Int arrays keep DSL values unsigned where byte storage differs.
                code = (f"val {var} = IntArray({expr(size)})" if kotlin
                        else f"int[] {var} = new int[{expr(size)}];")
            else:
                match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if match:
                    var, start, stop = match.groups()
                    if kotlin:
                        code = f"for ({var} in ({expr(start)}) until ({expr(stop)})) {{"
                    else:
                        code = f"for (int {var} = {expr(start)}; {var} < {expr(stop)}; ++{var}) {{"
                    lines.append("    " * indent + code)
                    indent += 1
                    continue
                match = re.fullmatch(r"(if|while)\s+(.+)", line)
                if match:
                    keyword, condition = match.groups()
                    lines.append("    " * indent + f"{keyword} ({expr(condition)}) {{")
                    indent += 1
                    continue
                if line.startswith("let "):
                    var, value = line[4:].split("=", 1)
                    code = (f"var {expr(var.strip())} = {expr(value.strip())}" if kotlin
                            else f"int {expr(var.strip())} = {expr(value.strip())};")
                else:
                    code = expr(line) + ("" if kotlin else ";")
            lines.append("    " * indent + code)
        if indent != 1:
            raise ValueError(f"{name}: unclosed block")
        lines.extend(["}", ""])

    if kotlin:
        lines.extend(["fun main(args: Array<String>) {", "    val n = args[1].toInt()",
                      "    val result = when (args[0]) {"])
        lines.extend(f'        "{x["id"]}" -> e_{x["id"]}(n)' for x in algorithms)
        lines.extend(['        else -> error("unknown event")', "    }",
                      "    println(result)", "}", ""])
    else:
        lines.extend(["static void Main(string[] args) {", "    int n = int.Parse(args[1]);",
                      "    int result;", "    switch (args[0]) {"])
        lines.extend(f'        case "{x["id"]}": result = e_{x["id"]}(n); break;' for x in algorithms)
        lines.extend(['        default: throw new ArgumentException("unknown event");',
                      "    }", "    Console.WriteLine(result);", "}", "}", ""])
    return "\n".join(lines)


def render_csharp():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["using System;", "class Championship {"]
    for item in algorithms:
        lines.append(f"    static int e_{item['id']}(int n) {{")
        scopes, blocks, serial = [{}], [], 0
        indent = 2

        def expression_cs(value):
            def replace(match):
                name = match.group(0)
                for scope in reversed(scopes):
                    if name in scope:
                        return scope[name]
                return name
            value = re.sub(r"\b[A-Za-z_]\w*\b", replace, value)
            return simple_div_expression(value, lambda a, b: f"(({a}) / ({b}))")

        def declare(name):
            nonlocal serial
            serial += 1
            renamed = f"v_{name}_{serial}"
            scopes[-1][name] = renamed
            return renamed

        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                if not blocks:
                    raise ValueError("unmatched C# end")
                blocks.pop()
                scopes.pop()
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                if not blocks or blocks[-1] != "if":
                    raise ValueError("unmatched C# else")
                scopes.pop()
                scopes.append({})
                lines.append("    " * (indent - 1) + "} else {")
                continue
            pad = "    " * indent
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                size = expression_cs(size)
                lines.append(pad + f"int[] {declare(name)} = new int[{size}];")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                start, stop = expression_cs(start), expression_cs(stop)
                scopes.append({})
                var = declare(name)
                lines.append(pad + f"for (int {var} = {start}; {var} < {stop}; ++{var}) {{")
                blocks.append("for")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} ({expression_cs(condition)}) {{")
                scopes.append({})
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expression_cs(value.strip())
                lines.append(pad + f"int {declare(name.strip())} = {value};")
            else:
                lines.append(pad + expression_cs(line) + ";")
        if blocks:
            raise ValueError("unclosed C# block: " + item["id"])
        lines.extend(["    }", ""])
    lines.extend(["    static void Main(string[] args) {", "        int n = int.Parse(args[1]);",
                  "        int result;", "        switch (args[0]) {"])
    lines.extend(f'            case "{x["id"]}": result = e_{x["id"]}(n); break;' for x in algorithms)
    lines.extend(['            default: throw new ArgumentException("unknown event");',
                  "        }", "        Console.WriteLine(result);", "    }", "}", ""])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=("python", "rust", "nim", "d", "kotlin", "csharp"), default="python")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    default_output = ROOT / "build" / ({"python":"championship_generated.py","rust":"championship_generated.rs","nim":"championship_generated.nim","d":"championship_generated.d","kotlin":"championship_generated.kt","csharp":"championship_generated.cs"}[args.target])
    output = args.output or default_output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text({"python":render,"rust":render_rust,"nim":render_nim,"d":render_d,"kotlin":lambda: render_managed("kotlin"),"csharp":render_csharp}[args.target](), encoding="utf-8")
    print(f"Generated {len(json.loads(DSL_PATH.read_text()))} events for {args.target}: {output}")
if __name__ == "__main__":
    main()
