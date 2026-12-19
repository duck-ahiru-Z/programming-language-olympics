#!/usr/bin/env python3
"""Render the championship event DSL to a standalone Python implementation."""
import argparse
import ast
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


def parse_dsl_expression(text):
    return ast.parse(text.replace("&&", " and ").replace("||", " or "), mode="eval").body

def fortran_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Subscript):
        return f"{fortran_value(node.value)}({fortran_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        a, b = fortran_value(node.left), fortran_value(node.right)
        if isinstance(node.op, ast.Mod):
            return f"mod({a}, {b})"
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"({fortran_value(node.args[0])} / {fortran_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "/=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({fortran_value(node.left)} {op} {fortran_value(node.comparators[0])})"
    raise ValueError("unsupported Fortran expression: " + ast.dump(node))

def fortran_expr(text):
    return fortran_value(parse_dsl_expression(text))

def fortran_condition(node, indent):
    # Fortran does not guarantee short circuit evaluation. Emit guarded statements.
    pad = "    " * indent
    if isinstance(node, ast.BoolOp):
        lines = fortran_condition(node.values[0], indent)
        for value in node.values[1:]:
            test = "cond" if isinstance(node.op, ast.And) else ".not. cond"
            lines.append(pad + f"if ({test}) then")
            lines.extend(fortran_condition(value, indent + 1))
            lines.append(pad + "end if")
        return lines
    return [pad + f"cond = {fortran_value(node)}"]

def render_fortran():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["module championship", "  use iso_fortran_env, only: int32",
             "  implicit none", "contains"]
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                arrays.add(match.group(2))
            match = re.match(r"(?:let|for)\s+(\w+)", line)
            if match:
                variables.add(match.group(1))
        if arrays & variables or "n" in arrays | variables or "cond" in arrays | variables:
            raise ValueError("Fortran name collision: " + item["id"])
        lines.extend([f"  integer(int32) function e_{item['id']}(n) result(answer)",
                      "    integer(int32), intent(in) :: n", "    logical :: cond"])
        if variables:
            lines.append("    integer(int32) :: " + ", ".join(sorted(variables)))
        for array in sorted(arrays):
            lines.append(f"    integer(int32), allocatable :: {array}(:)")
        indent, blocks = 2, []
        for line in body:
            pad = "    " * indent
            if line == "end":
                if not blocks:
                    raise ValueError("unmatched Fortran end")
                block = blocks.pop()
                indent -= 1
                lines.append("    " * indent + ("end if" if block == "if" else "end do"))
                continue
            if line == "else":
                if not blocks or blocks[-1] != "if":
                    raise ValueError("unmatched Fortran else")
                lines.append("    " * (indent - 1) + "else")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.extend([pad + f"allocate({name}(0:({fortran_expr(size)})-1))",
                              pad + f"{name} = 0"])
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                var, start, stop = match.groups()
                lines.append(pad + f"do {var} = {fortran_expr(start)}, ({fortran_expr(stop)})-1")
                blocks.append("do")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                if keyword == "while":
                    lines.append(pad + "do")
                    blocks.append("do")
                    indent += 1
                    lines.extend(fortran_condition(parse_dsl_expression(condition), indent))
                    lines.append("    " * indent + "if (.not. cond) exit")
                else:
                    lines.extend(fortran_condition(parse_dsl_expression(condition), indent))
                    lines.append(pad + "if (cond) then")
                    blocks.append("if")
                    indent += 1
                continue
            if line.startswith("let "):
                line = line[4:]
            if line.startswith("return "):
                lines.extend([pad + "answer = " + fortran_expr(line[7:]), pad + "return"])
            else:
                left, right = line.split("=", 1)
                lines.append(pad + fortran_expr(left.strip()) + " = " + fortran_expr(right.strip()))
        if blocks:
            raise ValueError("unclosed Fortran block: " + item["id"])
        lines.extend(["  end function", ""])
    lines.extend(["end module", "program main", "  use championship", "  implicit none",
                  "  character(len=128) :: event, arg", "  integer(int32) :: n, answer",
                  "  call get_command_argument(1, event)", "  call get_command_argument(2, arg)",
                  "  read(arg, *) n", "  select case (trim(event))"])
    lines.extend(f'  case ("{x["id"]}"); answer = e_{x["id"]}(n)' for x in algorithms)
    lines.extend(["  case default; stop 1", "  end select", "  write(*, '(I0)') answer",
                  "end program", ""])
    return "\n".join(lines)


def scala_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Subscript):
        return f"{scala_value(node.value)}({scala_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        a, b = scala_value(node.left), scala_value(node.right)
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "%"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"({scala_value(node.args[0])} / {scala_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({scala_value(node.left)} {op} {scala_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(scala_value(v) for v in node.values) + ")"
    raise ValueError("unsupported Scala expression: " + ast.dump(node))

def scala_expr(text):
    return scala_value(parse_dsl_expression(text))

def render_scala():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["object ScalaChampionship {"]
    for item in algorithms:
        lines.append(f"  def e_{item['id']}(n: Int): Int = {{")
        indent = 2
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                indent -= 1
                if indent < 2:
                    raise ValueError(f"{item['id']}: unmatched end")
                lines.append("  " * indent + "}")
                continue
            if line == "else":
                indent -= 1
                lines.append("  " * indent + "} else {")
                indent += 1
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                code = f"val {name} = new Array[Int]({scala_expr(size)})"
            else:
                match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if match:
                    var, start, stop = match.groups()
                    lines.append("  " * indent + f"for ({var} <- ({scala_expr(start)}) until ({scala_expr(stop)})) {{")
                    indent += 1
                    continue
                match = re.fullmatch(r"(if|while)\s+(.+)", line)
                if match:
                    keyword, condition = match.groups()
                    lines.append("  " * indent + f"{keyword} ({scala_expr(condition)}) {{")
                    indent += 1
                    continue
                if line.startswith("let "):
                    name, value = line[4:].split("=", 1)
                    code = f"var {name.strip()} = {scala_expr(value.strip())}"
                elif line.startswith("return "):
                    code = "return " + scala_expr(line[7:])
                else:
                    left, right = line.split("=", 1)
                    code = scala_expr(left.strip()) + " = " + scala_expr(right.strip())
            lines.append("  " * indent + code)
        if indent != 2:
            raise ValueError(f"{item['id']}: unclosed block")
        lines.extend(["  }", ""])
    lines.extend(["  def main(args: Array[String]): Unit = {", "    val n = args(1).toInt",
                  "    val result = args(0) match {"])
    lines.extend(f'      case "{x["id"]}" => e_{x["id"]}(n)' for x in algorithms)
    lines.extend(['      case _ => throw new IllegalArgumentException("unknown event")',
                  "    }", "    println(result)", "  }", "}", ""])
    return "\n".join(lines)


def awk_expression(text):
    return simple_div_expression(text, lambda a, b: f"divi({a}, {b})")

def render_awk():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["# Generated from championship_algorithms.json",
             "function divi(a, b) { return int(a / b) }", ""]
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        locals_ = {"__idx"}
        for line in body:
            match = re.match(r"(?:array|byte|let|for)\s+(\w+)", line)
            if match:
                locals_.add(match.group(1))
        locals_.discard("n")
        lines.append(f"function e_{item['id']}(n,    {', '.join(sorted(locals_))}) {{")
        indent = 1
        for line in body:
            pad = "    " * indent
            if line == "end":
                indent -= 1
                if indent < 1:
                    raise ValueError(f"{item['id']}: unmatched end")
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                lines.append("    " * (indent - 1) + "} else {")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"for (__idx = 0; __idx < ({awk_expression(size)}); ++__idx) {name}[__idx] = 0")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                var, start, stop = match.groups()
                lines.append(pad + f"for ({var} = {awk_expression(start)}; {var} < ({awk_expression(stop)}); ++{var}) {{")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} ({awk_expression(condition)}) {{")
                indent += 1
                continue
            if line.startswith("let "):
                line = line[4:]
            lines.append(pad + awk_expression(line))
        if indent != 1:
            raise ValueError(f"{item['id']}: unclosed block")
        lines.extend(["}", ""])
    lines.extend(["BEGIN {", "    n = ARGV[2] + 0"])
    for i, item in enumerate(algorithms):
        prefix = "if" if i == 0 else "else if"
        lines.append(f'    {prefix} (ARGV[1] == "{item["id"]}") result = e_{item["id"]}(n)')
    lines.extend(["    else exit 1", '    printf "%.0f\\n", result', "    exit", "}", ""])
    return "\n".join(lines)


def functional_value(node, target):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "n"
        name = "v_" + node.id
        return f"(!{name})" if target == "ocaml" else name
    if isinstance(node, ast.Subscript):
        name = "v_" + node.value.id
        index = functional_value(node.slice, target)
        return f"(!{name}).({index})" if target == "ocaml" else f"{name}[{index}]"
    if isinstance(node, ast.BinOp):
        a, b = functional_value(node.left, target), functional_value(node.right, target)
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "mod"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        op = "/" if target == "ocaml" else "div"
        return f"({functional_value(node.args[0], target)} {op} {functional_value(node.args[1], target)})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "=", ast.NotEq: "<>", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({functional_value(node.left, target)} {op} {functional_value(node.comparators[0], target)})"
    if isinstance(node, ast.BoolOp):
        op = (" && " if isinstance(node.op, ast.And) else " || ") if target == "ocaml" else (
            " and " if isinstance(node.op, ast.And) else " or ")
        return "(" + op.join(functional_value(v, target) for v in node.values) + ")"
    raise ValueError("unsupported expression: " + ast.dump(node))

def functional_expr(text, target):
    return functional_value(parse_dsl_expression(text), target)

def render_ocaml():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda value: functional_expr(value, "ocaml")
    lines = []
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            match = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if match:
                (arrays if match.group(1) in ("array", "byte") else variables).add(match.group(2))
        if arrays & variables or "n" in arrays | variables:
            raise ValueError("OCaml name collision: " + item["id"])
        lines.append(f"let e_{item['id']} n =")
        for name in sorted(variables):
            lines.append(f"  let v_{name} = ref 0 in")
        for name in sorted(arrays):
            lines.append(f"  let v_{name} = ref [||] in")
        indent, blocks, serial = 1, [], 0
        for line in body:
            pad = "  " * indent
            if line == "end":
                block = blocks.pop()
                indent -= 1
                lines.append("  " * indent + ("() end;" if block == "if" else "() done;"))
                continue
            if line == "else":
                lines.append("  " * (indent - 1) + "() end else begin")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"v_{name} := Array.make ({expr(size)}) 0;")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                serial += 1
                loop = f"loop_{serial}"
                lines.append(pad + f"for {loop} = {expr(start)} to ({expr(stop)}) - 1 do")
                blocks.append("for")
                indent += 1
                lines.append("  " * indent + f"v_{name} := {loop};")
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + (f"if {expr(condition)} then begin" if keyword == "if"
                                    else f"while {expr(condition)} do"))
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + expr(line[7:]))
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                op = "<-" if "[" in left else ":="
                left = left.strip()
                dest = expr(left) if "[" in left else "v_" + left
                lines.append(pad + f"{dest} {op} {expr(right.strip())};")
        if blocks:
            raise ValueError("unclosed OCaml block: " + item["id"])
        lines.extend(["", ""])
    lines.extend(["let () =", "  let n = int_of_string Sys.argv.(2) in",
                  "  let answer = match Sys.argv.(1) with"])
    lines.extend(f'    | "{x["id"]}" -> e_{x["id"]} n' for x in algorithms)
    lines.extend(['    | _ -> failwith "unknown event" in', '  Printf.printf "%d\\n" answer', ""])
    return "\n".join(lines)

def render_pascal():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda value: functional_expr(value, "pascal")
    lines = ["program Championship;", "{$mode objfpc}", "{$B-}", "uses SysUtils;", ""]
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            match = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if match:
                (arrays if match.group(1) in ("array", "byte") else variables).add(match.group(2))
        if arrays & variables or "n" in arrays | variables:
            raise ValueError("Pascal name collision: " + item["id"])
        lines.append(f"function e_{item['id']}(n: LongInt): LongInt;")
        if arrays or variables:
            lines.append("var")
            for name in sorted(arrays):
                lines.append(f"  v_{name}: array of LongInt;")
            if variables:
                lines.append("  " + ", ".join("v_" + x for x in sorted(variables)) + ": LongInt;")
        lines.append("begin")
        indent, blocks = 1, []
        for line in body:
            pad = "  " * indent
            if line == "end":
                blocks.pop()
                indent -= 1
                lines.append("  " * indent + "end;")
                continue
            if line == "else":
                lines.append("  " * (indent - 1) + "end else begin")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"SetLength(v_{name}, {expr(size)});")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                lines.append(pad + f"for v_{name} := {expr(start)} to ({expr(stop)}) - 1 do begin")
                blocks.append("for")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                tail = "then begin" if keyword == "if" else "do begin"
                lines.append(pad + f"{keyword} {expr(condition)} {tail}")
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("return "):
                lines.extend([pad + f"Result := {expr(line[7:])};", pad + "Exit;"])
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                lines.append(pad + f"{expr(left.strip())} := {expr(right.strip())};")
        if blocks:
            raise ValueError("unclosed Pascal block: " + item["id"])
        lines.extend(["end;", ""])
    lines.extend(["var n, answer: LongInt; event_name: string;", "begin",
                  "  event_name := ParamStr(1); n := StrToInt(ParamStr(2));"])
    for i, item in enumerate(algorithms):
        prefix = "if" if i == 0 else "else if"
        lines.append(f"  {prefix} event_name = '{item['id']}' then answer := e_{item['id']}(n)")
    lines.extend(["  else Halt(1);", "  WriteLn(answer);", "end.", ""])
    return "\n".join(lines)


def tcl_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "$n" if node.id == "n" else "$v_" + node.id
    if isinstance(node, ast.Subscript):
        index = tcl_value(node.slice)
        return f"[lindex $v_{node.value.id} [expr {{{index}}}]]"
    if isinstance(node, ast.BinOp):
        a, b = tcl_value(node.left), tcl_value(node.right)
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "%"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"({tcl_value(node.args[0])} / {tcl_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({tcl_value(node.left)} {op} {tcl_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(tcl_value(v) for v in node.values) + ")"
    raise ValueError("unsupported Tcl expression: " + ast.dump(node))

def tcl_expr(text):
    return tcl_value(parse_dsl_expression(text))

def render_tcl():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ['if {$argv eq "--version"} { puts [info patchlevel]; exit }', ""]
    for item in algorithms:
        lines.append(f"proc e_{item['id']} {{n}} {{")
        indent, blocks = 1, []
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                blocks.pop()
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                lines.append("    " * (indent - 1) + "} else {")
                continue
            pad = "    " * indent
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"set v_{name} [lrepeat [expr {{{tcl_expr(size)}}}] 0]")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                lines.append(pad + f"for {{set v_{name} [expr {{{tcl_expr(start)}}}]}} "
                             + f"{{$v_{name} < {tcl_expr(stop)}}} {{incr v_{name}}} {{")
                blocks.append("for")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} {{{tcl_expr(condition)}}} {{")
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + f"return [expr {{{tcl_expr(line[7:])}}}]")
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                left, right = left.strip(), tcl_expr(right.strip())
                match = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if match:
                    name, index = match.groups()
                    lines.append(pad + f"lset v_{name} [expr {{{tcl_expr(index)}}}] [expr {{{right}}}]")
                else:
                    lines.append(pad + f"set v_{left} [expr {{{right}}}]")
        if blocks:
            raise ValueError("unclosed Tcl block: " + item["id"])
        lines.extend(["}", ""])
    lines.extend(["set event [lindex $argv 0]", "set n [expr {int([lindex $argv 1])}]",
                  "switch -- $event {"])
    lines.extend(f"    {x['id']} {{ puts [e_{x['id']} $n] }}" for x in algorithms)
    lines.extend(["    default { exit 1 }", "}", ""])
    return "\n".join(lines)


def render_luajit():
    source = (ROOT / "src/championship.lua").read_text(encoding="utf-8")
    division = "return a//b"
    output = "print(events[arg[1]](tonumber(arg[2])))"
    if source.count(division) != 1 or source.count(output) != 1:
        raise ValueError("Lua source changed; review LuaJIT translation")
    source = source.replace(division, "return math.floor(a/b)")
    return source.replace(output, 'io.write(string.format("%.0f", events[arg[1]](tonumber(arg[2]))), string.char(10))')


def r_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"v_{node.value.id}[({r_value(node.slice)}) + 1]"
    if isinstance(node, ast.BinOp):
        a, b = r_value(node.left), r_value(node.right)
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "%%"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"({r_value(node.args[0])} %/% {r_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({r_value(node.left)} {op} {r_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(r_value(v) for v in node.values) + ")"
    raise ValueError("unsupported R expression: " + ast.dump(node))

def render_r():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda text: r_value(parse_dsl_expression(text))
    lines = []
    for item in algorithms:
        lines.append(f"e_{item['id']} <- function(n) {{")
        indent, blocks = 1, []
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            pad = "    " * indent
            if line == "end":
                kind, var = blocks.pop()
                if kind == "for":
                    lines.append(pad + f"v_{var} <- v_{var} + 1")
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                lines.append("    " * (indent - 1) + "} else {")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"v_{name} <- numeric({expr(size)})")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                lines.append(pad + f"v_{name} <- {expr(start)}")
                lines.append(pad + f"while (v_{name} < {expr(stop)}) {{")
                blocks.append(("for", name))
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} ({expr(condition)}) {{")
                blocks.append((keyword, None))
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + f"return({expr(line[7:])})")
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                lines.append(pad + f"{expr(left.strip())} <- {expr(right.strip())}")
        if blocks:
            raise ValueError("unclosed R block: " + item["id"])
        lines.extend(["}", ""])
    lines.extend(["args <- commandArgs(trailingOnly=TRUE)", "n <- as.numeric(args[[2]])", "events <- list("])
    lines.extend(f'    "{x["id"]}"=e_{x["id"]}' + ("," if i < len(algorithms)-1 else "")
                 for i, x in enumerate(algorithms))
    lines.extend([")", "answer <- events[[args[[1]]]](n)", 'cat(sprintf("%.0f", answer), "\\n", sep="")', ""])
    return "\n".join(lines)

def lisp_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"(aref v_{node.value.id} {lisp_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "mod"}.get(type(node.op))
        if op:
            return f"({op} {lisp_value(node.left)} {lisp_value(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"(floor {lisp_value(node.args[0])} {lisp_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "=", ast.NotEq: "/=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({op} {lisp_value(node.left)} {lisp_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = "and" if isinstance(node.op, ast.And) else "or"
        return f"({op} " + " ".join(lisp_value(v) for v in node.values) + ")"
    raise ValueError("unsupported Lisp expression: " + ast.dump(node))

def render_lisp():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda text: lisp_value(parse_dsl_expression(text))
    lines = []
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            match = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if match:
                (arrays if match.group(1) in ("array", "byte") else variables).add(match.group(2))
        if arrays & variables or "n" in arrays | variables:
            raise ValueError("Lisp name collision: " + item["id"])
        lines.append(f"(defun e_{item['id']} (n)")
        bindings = [f"(v_{x} 0)" for x in sorted(variables)] + [f"(v_{x} nil)" for x in sorted(arrays)]
        lines.append("  (let (" + " ".join(bindings) + ")")
        indent, blocks, serial = 2, [], 0
        for line in body:
            pad = "  " * indent
            if line == "end":
                block = blocks.pop()
                indent -= 1
                lines.append("  " * indent + ("))" if block == "if" else ")"))
                continue
            if line == "else":
                lines.append("  " * (indent - 1) + ") (progn")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"(setf v_{name} (make-array {expr(size)} :initial-element 0))")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                serial += 1
                lines.append(pad + f"(loop for loop_{serial} from {expr(start)} below {expr(stop)} do")
                indent += 1
                lines.append("  " * indent + f"(setf v_{name} loop_{serial})")
                blocks.append("for")
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + (f"(if {expr(condition)} (progn" if keyword == "if"
                                    else f"(loop while {expr(condition)} do"))
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + f"(return-from e_{item['id']} {expr(line[7:])})")
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                lines.append(pad + f"(setf {expr(left.strip())} {expr(right.strip())})")
        if blocks:
            raise ValueError("unclosed Lisp block: " + item["id"])
        lines.extend(["  ))", ""])
    lines.extend(["(let* ((args #+sbcl (cdr sb-ext:*posix-argv*) #+clisp ext:*args* #+ecl (last (ext:command-args) 2) #+abcl ext:*command-line-argument-list*",
                  "              #-(or sbcl clisp ecl abcl) (error \"unsupported Lisp\"))",
                  "       (name (intern (string-upcase (concatenate 'string \"e_\" (first args)))))",
                  "       (n (parse-integer (second args))))",
                  "  (format t \"~D~%\" (funcall name n)))", ""])
    return "\n".join(lines)


def scheme_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"(vector-ref v_{node.value.id} {scheme_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "modulo"}.get(type(node.op))
        if op:
            return f"({op} {scheme_value(node.left)} {scheme_value(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"(quotient {scheme_value(node.args[0])} {scheme_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "=", ast.NotEq: "not-equal", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            a, b = scheme_value(node.left), scheme_value(node.comparators[0])
            return f"(not (= {a} {b}))" if op == "not-equal" else f"({op} {a} {b})"
    if isinstance(node, ast.BoolOp):
        op = "and" if isinstance(node.op, ast.And) else "or"
        return f"({op} " + " ".join(scheme_value(v) for v in node.values) + ")"
    raise ValueError("unsupported Scheme expression: " + ast.dump(node))

def render_scheme():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda text: scheme_value(parse_dsl_expression(text))
    lines = []
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            match = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if match:
                (arrays if match.group(1) in ("array", "byte") else variables).add(match.group(2))
        if arrays & variables or "n" in arrays | variables:
            raise ValueError("Scheme name collision: " + item["id"])
        lines.append(f"(define (e_{item['id']} n)")
        bindings = [f"(v_{x} 0)" for x in sorted(variables)] + [f"(v_{x} #f)" for x in sorted(arrays)]
        lines.append("  (let (" + " ".join(bindings) + ")")
        indent, blocks = 2, []
        for line in body:
            pad = "  " * indent
            if line == "end":
                kind, has_else = blocks.pop()
                indent -= 1
                close = "))" if kind == "if" and has_else else (") #f)" if kind == "if" else ")")
                lines.append("  " * indent + close)
                continue
            if line == "else":
                blocks[-1] = ("if", True)
                lines.append("  " * (indent - 1) + ") (begin")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"(set! v_{name} (make-vector {expr(size)} 0))")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                lines.append(pad + f"(do ((v_{name} {expr(start)} (+ v_{name} 1))) ((>= v_{name} {expr(stop)}))")
                blocks.append(("for", False))
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + (f"(if {expr(condition)} (begin" if keyword == "if"
                                    else f"(do () ((not {expr(condition)}))"))
                blocks.append((keyword, False))
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + expr(line[7:]))
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                left, right = left.strip(), expr(right.strip())
                match = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if match:
                    name, index = match.groups()
                    lines.append(pad + f"(vector-set! v_{name} {expr(index)} {right})")
                else:
                    lines.append(pad + f"(set! v_{left} {right})")
        if blocks:
            raise ValueError("unclosed Scheme block: " + item["id"])
        lines.extend(["  ))", ""])
    lines.extend(["(define args (cdr (command-line)))", "(define n (string->number (cadr args)))",
                  "(define answer (case (string->symbol (car args))"])
    lines.extend(f"  (({x['id']}) (e_{x['id']} n))" for x in algorithms)
    lines.extend(["  (else (error \"unknown event\"))))", "(display answer)", "(newline)", ""])
    return "\n".join(lines)


def clojure_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "@v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"(aget @v_{node.value.id} {clojure_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "mod"}.get(type(node.op))
        if op:
            return f"({op} {clojure_value(node.left)} {clojure_value(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"(quot {clojure_value(node.args[0])} {clojure_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "=", ast.NotEq: "not=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({op} {clojure_value(node.left)} {clojure_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = "and" if isinstance(node.op, ast.And) else "or"
        return f"({op} " + " ".join(clojure_value(v) for v in node.values) + ")"
    raise ValueError("unsupported Clojure expression: " + ast.dump(node))

def render_clojure():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda text: clojure_value(parse_dsl_expression(text))
    lines = []
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            match = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if match:
                (arrays if match.group(1) in ("array", "byte") else variables).add(match.group(2))
        if arrays & variables or "n" in arrays | variables:
            raise ValueError("Clojure name collision: " + item["id"])
        lines.append(f"(defn e_{item['id']} [n]")
        bindings = [f"v_{x} (volatile! 0)" for x in sorted(variables)] + [
            f"v_{x} (volatile! nil)" for x in sorted(arrays)]
        lines.append("  (let [" + " ".join(bindings) + "]")
        indent, blocks = 2, []
        for line in body:
            pad = "  " * indent
            if line == "end":
                kind, name, has_else = blocks.pop()
                if kind == "for":
                    lines.append(pad + f"(vswap! v_{name} inc)")
                indent -= 1
                close = "))" if kind == "if" and has_else else (") nil)" if kind == "if" else ")")
                lines.append("  " * indent + close)
                continue
            if line == "else":
                kind, name, _ = blocks[-1]
                blocks[-1] = (kind, name, True)
                lines.append("  " * (indent - 1) + ") (do")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"(vreset! v_{name} (long-array {expr(size)}))")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                lines.append(pad + f"(vreset! v_{name} {expr(start)})")
                lines.append(pad + f"(while (< @v_{name} {expr(stop)})")
                blocks.append(("for", name, False))
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + (f"(if {expr(condition)} (do" if keyword == "if"
                                    else f"(while {expr(condition)}"))
                blocks.append((keyword, None, False))
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + expr(line[7:]))
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                left, right = left.strip(), expr(right.strip())
                match = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if match:
                    name, index = match.groups()
                    lines.append(pad + f"(aset-long @v_{name} {expr(index)} (long {right}))")
                else:
                    lines.append(pad + f"(vreset! v_{left} {right})")
        if blocks:
            raise ValueError("unclosed Clojure block: " + item["id"])
        lines.extend(["  ))", ""])
    lines.append("(def events {")
    lines.extend(f'  "{x["id"]}" e_{x["id"]}' for x in algorithms)
    lines.extend(["})", "(let [args *command-line-args* n (Long/parseLong (second args))]",
                  "  (println ((get events (first args)) n)))", ""])
    return "\n".join(lines)


def native_expression(text, target, scopes):
    def replace(match):
        name = match.group(0)
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        return name
    text = re.sub(r"\b[A-Za-z_]\w*\b", replace, text)
    operator = "~/" if target == "dart" else "/"
    return simple_div_expression(text, lambda a, b: f"(({a}) {operator} ({b}))")

def render_swift_dart(target):
    if target not in ("swift", "dart"):
        raise ValueError("unknown target")
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    swift = target == "swift"
    lines = []
    for item in algorithms:
        lines.append(f"func e_{item['id']}(_ n: Int) -> Int {{" if swift
                     else f"int e_{item['id']}(int n) {{")
        scopes, blocks, serial, indent = [{}], [], 0, 1

        def expr(value):
            return native_expression(value, target, scopes)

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
                    raise ValueError("unmatched end: " + item["id"])
                blocks.pop()
                scopes.pop()
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                lines.append("    " * (indent - 1) + "} else {")
                continue
            pad = "    " * indent
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                size = expr(size)
                var = declare(name)
                lines.append(pad + (f"var {var} = Array(repeating: 0, count: {size})" if swift
                                    else f"final {var} = List<int>.filled({size}, 0);"))
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                start, stop = expr(start), expr(stop)
                scopes.append({})
                var = declare(name)
                lines.append(pad + (f"for {var} in stride(from: {start}, to: {stop}, by: 1) {{" if swift
                                    else f"for (var {var} = {start}; {var} < {stop}; {var}++) {{"))
                blocks.append("for")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} ({expr(condition)}) {{")
                scopes.append({})
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expr(value.strip())
                lines.append(pad + f"var {declare(name.strip())} = {value}" + ("" if swift else ";"))
            else:
                lines.append(pad + expr(line) + ("" if swift else ";"))
        if blocks:
            raise ValueError("unclosed block: " + item["id"])
        lines.extend(["}", ""])
    if swift:
        lines.extend(["let args = CommandLine.arguments", "let n = Int(args[2])!",
                      "let result: Int", "switch args[1] {"])
        lines.extend(f'case "{x["id"]}": result = e_{x["id"]}(n)' for x in algorithms)
        lines.extend(['default: fatalError("unknown event")', "}", "print(result)", ""])
    else:
        lines.extend(["void main(List<String> args) {", "    final n = int.parse(args[1]);",
                      "    int result;", "    switch (args[0]) {"])
        lines.extend(f'        case "{x["id"]}": result = e_{x["id"]}(n); break;' for x in algorithms)
        lines.extend(["        default: throw ArgumentError('unknown event');", "    }",
                      "    print(result);", "}", ""])
    return "\n".join(lines)


def julia_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"v_{node.value.id}[({julia_value(node.slice)}) + 1]"
    if isinstance(node, ast.BinOp):
        a, b = julia_value(node.left), julia_value(node.right)
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
        if isinstance(node.op, ast.Mod):
            return f"mod({a}, {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"div({julia_value(node.args[0])}, {julia_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({julia_value(node.left)} {op} {julia_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(julia_value(v) for v in node.values) + ")"
    raise ValueError("unsupported Julia expression: " + ast.dump(node))

def render_julia():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    expr = lambda value: julia_value(parse_dsl_expression(value))
    lines = []
    for item in algorithms:
        lines.append(f"function e_{item['id']}(n::Int)")
        indent, blocks = 1, []
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            pad = "    " * indent
            if line == "end":
                kind, name = blocks.pop()
                if kind == "for":
                    lines.append(pad + f"v_{name} += 1")
                indent -= 1
                lines.append("    " * indent + "end")
                continue
            if line == "else":
                lines.append("    " * (indent - 1) + "else")
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                lines.append(pad + f"v_{name} = zeros(Int, {expr(size)})")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                lines.append(pad + f"v_{name} = {expr(start)}")
                lines.append(pad + f"while v_{name} < {expr(stop)}")
                blocks.append(("for", name))
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} {expr(condition)}")
                blocks.append((keyword, None))
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + f"return {expr(line[7:])}")
            else:
                if line.startswith("let "):
                    line = line[4:]
                left, right = line.split("=", 1)
                lines.append(pad + f"{expr(left.strip())} = {expr(right.strip())}")
        if blocks:
            raise ValueError("unclosed Julia block: " + item["id"])
        lines.extend(["end", ""])
    lines.extend(["n = parse(Int, ARGS[2])", "result = if ARGS[1] == \"startup\"", "    e_startup(n)"])
    for item in algorithms[1:]:
        lines.extend([f'elseif ARGS[1] == "{item["id"]}"', f'    e_{item["id"]}(n)'])
    lines.extend(['else', '    error("unknown event")', 'end', 'println(result)', ''])
    return "\n".join(lines)



def zig_value(node, resolve):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return resolve(node.id)
    if isinstance(node, ast.Subscript):
        return f"{resolve(node.value.id)}[@as(usize, @intCast({zig_value(node.slice, resolve)}))]"
    if isinstance(node, ast.BinOp):
        a, b = zig_value(node.left, resolve), zig_value(node.right, resolve)
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
        if isinstance(node.op, ast.Mod):
            return f"@mod({a}, {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"@divTrunc({zig_value(node.args[0], resolve)}, {zig_value(node.args[1], resolve)})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"({zig_value(node.left, resolve)} {op} {zig_value(node.comparators[0], resolve)})"
    if isinstance(node, ast.BoolOp):
        op = " and " if isinstance(node.op, ast.And) else " or "
        return "(" + op.join(zig_value(v, resolve) for v in node.values) + ")"
    raise ValueError("unsupported Zig expression: " + ast.dump(node))

def render_zig():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ['const std = @import("std");', "const allocator = std.heap.page_allocator;", ""]
    for item in algorithms:
        lines.append(f"fn e_{item['id']}(n: i64) i64 {{")
        if not re.search(r"\bn\b", item["body"]):
            lines.append("    _ = n;")
        scopes, blocks, declarations, serial, indent = [{}], [], [], 0, 1

        def find(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            return None

        def resolve(name):
            entry = find(name)
            return entry["name"] if entry else name

        def expr(text):
            return zig_value(parse_dsl_expression(text), resolve)

        def declare(name, mutable=False):
            nonlocal serial
            serial += 1
            entry = {"name": f"v_{name}_{serial}", "mutable": mutable}
            scopes[-1][name] = entry
            return entry

        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                if not blocks:
                    raise ValueError("unmatched Zig end")
                blocks.pop()
                scopes.pop()
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                lines.append("    " * (indent - 1) + "} else {")
                continue
            pad = "    " * indent
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                size = expr(size)
                var = declare(name)["name"]
                lines.extend([pad + f"const {var} = allocator.alloc(i64, @intCast({size})) catch unreachable;",
                              pad + f"defer allocator.free({var});", pad + f"@memset({var}, 0);"])
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                start, stop = expr(start), expr(stop)
                scopes.append({})
                var = declare(name, True)["name"]
                lines.extend([pad + f"var {var}: i64 = {start};",
                              pad + f"while ({var} < {stop}) : ({var} += 1) {{"])
                blocks.append("for")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                lines.append(pad + f"{keyword} ({expr(condition)}) {{")
                scopes.append({})
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expr(value.strip())
                entry = declare(name.strip())
                declarations.append((len(lines), entry))
                lines.append(pad + f"DECL {entry['name']}: i64 = {value};")
            else:
                if line.startswith("return "):
                    lines.append(pad + f"return {expr(line[7:])};")
                else:
                    left, right = line.split("=", 1)
                    left = left.strip()
                    if re.fullmatch(r"\w+", left):
                        entry = find(left)
                        if not entry:
                            raise ValueError("unknown Zig variable " + left)
                        entry["mutable"] = True
                    lines.append(pad + f"{expr(left)} = {expr(right.strip())};")
        if blocks:
            raise ValueError("unclosed Zig block: " + item["id"])
        for index, entry in declarations:
            lines[index] = lines[index].replace("DECL ", "var " if entry["mutable"] else "const ", 1)
        lines.extend(["}", ""])
    lines.extend(["pub fn main() !void {", "    const args = try std.process.argsAlloc(allocator);",
                  "    defer std.process.argsFree(allocator, args);",
                  "    if (args.len != 3) return error.InvalidArguments;",
                  "    const n = try std.fmt.parseInt(i64, args[2], 10);"])
    for i, item in enumerate(algorithms):
        prefix = "const result: i64 = if" if i == 0 else "else if"
        lines.append(f'    {prefix} (std.mem.eql(u8, args[1], "{item["id"]}")) e_{item["id"]}(n)')
    lines.extend(["    else return error.UnknownEvent;",
                  '    try std.io.getStdOut().writer().print("{d}\\n", .{result});', "}", ""])
    return "\n".join(lines)


def render_groovy():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["package champgroovy", "import groovy.transform.CompileStatic", "@CompileStatic", "class Championship {"]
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
            return simple_div_expression(value, lambda a, b: f"(({a}).intdiv({b}))")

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
                    raise ValueError("unmatched Groovy end")
                blocks.pop()
                scopes.pop()
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                if not blocks or blocks[-1] != "if":
                    raise ValueError("unmatched Groovy else")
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
            raise ValueError("unclosed Groovy block: " + item["id"])
        lines.extend(["    }", ""])
    lines.extend(["    static void main(String[] args) {", "        int n = Integer.parseInt(args[1]);",
                  "        int result;", "        switch (args[0]) {"])
    lines.extend(f'            case "{x["id"]}": result = e_{x["id"]}(n); break;' for x in algorithms)
    lines.extend(['            default: throw new IllegalArgumentException("unknown event");',
                  "        }", "        println(result);", "    }", "}", ""])
    return "\n".join(lines)

def render_haxe():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["class Championship {"]
    for item in algorithms:
        lines.append(f"    static function e_{item['id']}(n:Int):Int {{")
        scopes, blocks, serial = [{}], [], 0
        indent = 2

        def expression_cs(value):
            if value.startswith("return "):
                return "return " + expression_cs(value[7:])
            assignment = re.search(r"(?<![<>=!])=(?!=)", value)
            if assignment:
                return (expression_cs(value[:assignment.start()].strip()) + " = " +
                        expression_cs(value[assignment.end():].strip()))
            def emit(node):
                if isinstance(node, ast.Constant) and isinstance(node.value, int):
                    return str(node.value)
                if isinstance(node, ast.Name):
                    for scope in reversed(scopes):
                        if node.id in scope:
                            return scope[node.id]
                    return node.id
                if isinstance(node, ast.Subscript):
                    return f"{emit(node.value)}[{emit(node.slice)}]"
                if isinstance(node, ast.BinOp):
                    op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"%"}.get(type(node.op))
                    if op:
                        return f"({emit(node.left)} {op} {emit(node.right)})"
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
                    return f"Std.int(({emit(node.args[0])}) / ({emit(node.args[1])}))"
                if isinstance(node, ast.Compare) and len(node.ops) == 1:
                    op = {ast.Eq:"==", ast.NotEq:"!=", ast.Lt:"<", ast.LtE:"<=",
                          ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
                    if op:
                        return f"({emit(node.left)} {op} {emit(node.comparators[0])})"
                if isinstance(node, ast.BoolOp):
                    op = " && " if isinstance(node.op, ast.And) else " || "
                    return "(" + op.join(emit(v) for v in node.values) + ")"
                raise ValueError("unsupported Haxe expression: " + ast.dump(node))
            return emit(parse_dsl_expression(value))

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
                    raise ValueError("unmatched Haxe end")
                blocks.pop()
                scopes.pop()
                indent -= 1
                lines.append("    " * indent + "}")
                continue
            if line == "else":
                if not blocks or blocks[-1] != "if":
                    raise ValueError("unmatched Haxe else")
                scopes.pop()
                scopes.append({})
                lines.append("    " * (indent - 1) + "} else {")
                continue
            pad = "    " * indent
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                size = expression_cs(size)
                lines.append(pad + f"var {declare(name)}:Array<Int> = [for (_ in 0...({size})) 0];")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                start, stop = expression_cs(start), expression_cs(stop)
                scopes.append({})
                var = declare(name)
                lines.append(pad + f"for ({var} in ({start})...({stop})) {{")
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
                lines.append(pad + f"var {declare(name.strip())}:Int = {value};")
            else:
                lines.append(pad + expression_cs(line) + ";")
        if blocks:
            raise ValueError("unclosed Haxe block: " + item["id"])
        lines.extend(["    }", ""])
    lines.extend(["    static function main() {", "        var args = Sys.args();",
                  "        var n = Std.parseInt(args[1]);", "        var result:Int = switch (args[0]) {"])
    lines.extend(f'            case "{x["id"]}": e_{x["id"]}(n);' for x in algorithms)
    lines.extend(['            default: throw "unknown event";', "        };", "        Sys.println(result);", "    }", "}", ""])
    return "\n".join(lines)



def haskell_value(node, scopes):
    def entry(name):
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        raise ValueError("unknown Haskell variable " + name)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return f"pure ({node.value} :: Int)"
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "pure n"
        name, kind = entry(node.id)
        if kind != "ref":
            raise ValueError("array used as scalar")
        return f"readIORef {name}"
    if isinstance(node, ast.Subscript):
        name, kind = entry(node.value.id)
        if kind != "array":
            raise ValueError("scalar used as array")
        return f"(do {{ i <- {haskell_value(node.slice, scopes)}; readArray {name} i }})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "mod"}.get(type(node.op))
        if op:
            return f"liftA2 ({op}) ({haskell_value(node.left, scopes)}) ({haskell_value(node.right, scopes)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div" and len(node.args) == 2:
        return f"liftA2 quot ({haskell_value(node.args[0], scopes)}) ({haskell_value(node.args[1], scopes)})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "/=", ast.Lt: "<", ast.LtE: "<=",
              ast.Gt: ">", ast.GtE: ">="}.get(type(node.ops[0]))
        if op:
            return f"liftA2 ({op}) ({haskell_value(node.left, scopes)}) ({haskell_value(node.comparators[0], scopes)})"
    if isinstance(node, ast.BoolOp):
        op = "andM" if isinstance(node.op, ast.And) else "orM"
        values = [haskell_value(v, scopes) for v in node.values]
        result = values[-1]
        for value in reversed(values[:-1]):
            result = f"{op} ({value}) ({result})"
        return result
    raise ValueError("unsupported Haskell expression: " + ast.dump(node))

def render_haskell():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["import Control.Applicative (liftA2)", "import Control.Exception",
             "import Control.Monad (when)", "import Data.Array.IO", "import Data.IORef",
             "import System.Environment (getArgs)", "",
             "data Result = Result Int deriving Show", "instance Exception Result",
             "handleResult :: Result -> IO Int", "handleResult (Result x) = pure x",
             "andM a b = do x <- a; if x then b else pure False",
             "orM a b = do x <- a; if x then pure True else b",
             "whileM :: IO Bool -> IO () -> IO ()",
             "whileM cond body = do", "    b <- cond",
             "    when b (body >> whileM cond body)", ""]
    for item in algorithms:
        ident = item["id"]
        lines.extend([f"e_{ident} :: Int -> IO Int", f"e_{ident} n = catch (body_{ident} n) handleResult",
                      f"body_{ident} :: Int -> IO Int", f"body_{ident} n = do"])
        scopes, blocks, serial, indent = [{}], [], 0, 1
        def expr(value):
            return haskell_value(parse_dsl_expression(value), scopes)
        def declare(name, kind):
            nonlocal serial
            serial += 1
            renamed = f"v_{name}_{serial}"
            scopes[-1][name] = (renamed, kind)
            return renamed
        def emit(value, level=None):
            lines.append("    " * (indent if level is None else level) + value)
        def lookup(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            raise ValueError("unknown Haskell assignment " + name)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, extra = blocks.pop()
                if kind == "for":
                    emit(f"modifyIORef' {extra} (+ 1)")
                if kind == "if":
                    emit("else pure ()", indent - 1)
                scopes.pop()
                indent -= 1
                continue
            if line == "else":
                if blocks[-1][0] != "if":
                    raise ValueError("unexpected Haskell else")
                blocks[-1] = ("else", None)
                scopes.pop()
                scopes.append({})
                emit("else do", indent - 1)
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                size = expr(size)
                serial += 1
                tmp = f"size_{serial}"
                emit(f"{tmp} <- {size}")
                var = declare(name, "array")
                emit(f"{var} <- newArray (0, {tmp} - 1) 0 :: IO (IOUArray Int Int)")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                start = expr(start)
                scopes.append({})
                var = declare(name, "ref")
                emit(f"{var} <- newIORef =<< ({start})")
                stop = expr(stop)
                emit(f"whileM (liftA2 (<) (readIORef {var}) ({stop})) $ do")
                blocks.append(("for", var))
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                condition = expr(condition)
                if keyword == "if":
                    serial += 1
                    cond = f"cond_{serial}"
                    emit(f"{cond} <- {condition}")
                    emit(f"if {cond} then do")
                else:
                    emit(f"whileM ({condition}) $ do")
                blocks.append((keyword, None))
                scopes.append({})
                indent += 1
                continue
            if line.startswith("return "):
                emit(f"throwIO . Result =<< ({expr(line[7:])})")
            elif line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expr(value.strip())
                var = declare(name.strip(), "ref")
                emit(f"{var} <- newIORef =<< ({value})")
            else:
                left, right = line.split("=", 1)
                left, right = left.strip(), right.strip()
                sub = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if sub:
                    var, kind = lookup(sub.group(1))
                    if kind != "array":
                        raise ValueError("invalid Haskell array assignment")
                    idx = expr(sub.group(2))
                    value = expr(right)
                    emit(f"do {{ i <- {idx}; x <- {value}; writeArray {var} i x }}")
                else:
                    var, kind = lookup(left)
                    if kind != "ref":
                        raise ValueError("invalid Haskell assignment")
                    emit(f"writeIORef {var} =<< ({expr(right)})")
        if blocks:
            raise ValueError("unclosed Haskell block: " + ident)
        lines.extend(['    fail "missing return"', ""])
    lines.extend(["main :: IO ()", "main = do", "    [event, size] <- getArgs",
                  "    let n = read size :: Int", "    result <- case event of"])
    lines.extend(f'        "{x["id"]}" -> e_{x["id"]} n' for x in algorithms)
    lines.extend(['        _ -> fail "unknown event"', "    print result", ""])
    return "\n".join(lines)


def fsharp_value(node, scopes):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        for scope in reversed(scopes):
            if node.id in scope:
                return scope[node.id]
        return node.id
    if isinstance(node, ast.Subscript):
        return f"{fsharp_value(node.value, scopes)}.[{fsharp_value(node.slice, scopes)}]"
    if isinstance(node, ast.BinOp):
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"%"}.get(type(node.op))
        if op:
            return f"({fsharp_value(node.left, scopes)} {op} {fsharp_value(node.right, scopes)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({fsharp_value(node.args[0], scopes)} / {fsharp_value(node.args[1], scopes)})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"<>", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({fsharp_value(node.left, scopes)} {op} {fsharp_value(node.comparators[0], scopes)})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(fsharp_value(v, scopes) for v in node.values) + ")"
    raise ValueError("unsupported F# expression: " + ast.dump(node))

def render_fsharp():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["module Championship", "", "exception Result of int", ""]
    for item in algorithms:
        lines.extend([f"let e_{item['id']} (n: int) : int =", "    try"])
        scopes, blocks, serial, indent = [{}], [], 0, 2
        def expr(value):
            return fsharp_value(parse_dsl_expression(value), scopes)
        def declare(name):
            nonlocal serial
            serial += 1
            renamed = f"v_{name}_{serial}"
            scopes[-1][name] = renamed
            return renamed
        def emit(value, level=None):
            lines.append("    " * (indent if level is None else level) + value)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                blocks.pop()
                scopes.pop()
                indent -= 1
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                emit("else", indent - 1)
                continue
            match = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if match:
                _, name, size = match.groups()
                size = expr(size)
                emit(f"let {declare(name)} = Array.zeroCreate<int> ({size})")
                continue
            match = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if match:
                name, start, stop = match.groups()
                start, stop = expr(start), expr(stop)
                scopes.append({})
                var = declare(name)
                emit(f"for {var} in ({start}) .. (({stop}) - 1) do")
                blocks.append("for")
                indent += 1
                continue
            match = re.fullmatch(r"(if|while)\s+(.+)", line)
            if match:
                keyword, condition = match.groups()
                emit(f"{keyword} {expr(condition)} " + ("then" if keyword == "if" else "do"))
                scopes.append({})
                blocks.append(keyword)
                indent += 1
                continue
            if line.startswith("return "):
                emit(f"raise (Result ({expr(line[7:])}))")
            elif line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expr(value.strip())
                emit(f"let mutable {declare(name.strip())} = {value}")
            else:
                left, right = line.split("=", 1)
                emit(f"{expr(left.strip())} <- {expr(right.strip())}")
        if blocks:
            raise ValueError("unclosed F# block: " + item["id"])
        lines.extend(['        failwith "missing return"', "    with Result x -> x", ""])
    lines.extend(["[<EntryPoint>]", "let main args =", "    let n = int args.[1]",
                  "    let result =", "        match args.[0] with"])
    lines.extend(f'        | "{x["id"]}" -> e_{x["id"]} n' for x in algorithms)
    lines.extend(['        | _ -> failwith "unknown event"', '    printfn "%d" result', "    0", ""])
    return "\n".join(lines)



def beam_expression(node, scopes, elixir):
    def value(n):
        return beam_expression(n, scopes, elixir)
    def lookup(name):
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        raise ValueError("unknown BEAM variable " + name)
    def get(name):
        return f"Process.get(:{name})" if elixir else f"get({name})"
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "n" if elixir else "N"
        name, kind = lookup(node.id)
        if kind != "scalar":
            raise ValueError("array used as scalar")
        return get(name)
    if isinstance(node, ast.Subscript):
        name, kind = lookup(node.value.id)
        if kind != "array":
            raise ValueError("scalar used as array")
        idx = f"({value(node.slice)} + 1)"
        return f":atomics.get({get(name)}, {idx})" if elixir else f"atomics:get({get(name)}, {idx})"
    if isinstance(node, ast.BinOp):
        a, b = value(node.left), value(node.right)
        if isinstance(node.op, ast.Mod):
            return f"Integer.mod({a}, {b})" if elixir else f"modp({a}, {b})"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return (f"div({value(node.args[0])}, {value(node.args[1])})" if elixir else
                f"({value(node.args[0])} div {value(node.args[1])})")
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        ops = ({ast.Eq:"==", ast.NotEq:"!=", ast.Lt:"<", ast.LtE:"<=", ast.Gt:">", ast.GtE:">="}
               if elixir else
               {ast.Eq:"=:=", ast.NotEq:"=/=", ast.Lt:"<", ast.LtE:"=<", ast.Gt:">", ast.GtE:">="})
        op = ops.get(type(node.ops[0]))
        if op:
            return f"({value(node.left)} {op} {value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = ((" and " if isinstance(node.op, ast.And) else " or ") if elixir else
              (" andalso " if isinstance(node.op, ast.And) else " orelse "))
        return "(" + op.join(value(v) for v in node.values) + ")"
    raise ValueError("unsupported BEAM expression: " + ast.dump(node))

def render_beam(target):
    elixir = target == "elixir"
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    def pad(s):
        return "\n".join("  " + line for line in s.splitlines())
    if elixir:
        lines = ["defmodule Championship do",
                 "  defp loop(test, body) do",
                 "    if test.() do", "      body.()", "      loop(test, body)", "    end", "  end"]
    else:
        lines = ["-module(championship).", "-export([main/0]).",
                 "modp(A, B) -> ((A rem B) + B) rem B.",
                 "loop(Test, Body) -> case Test() of true -> Body(), loop(Test, Body); false -> ok end."]
    for item in algorithms:
        serial = 0
        scopes = [{}]
        source = [x.strip() for x in item["body"].splitlines() if x.strip()]
        pos = 0
        def expr(s):
            return beam_expression(parse_dsl_expression(s), scopes, elixir)
        def declare(name, kind):
            nonlocal serial
            serial += 1
            key = f"v_{name}_{serial}"
            scopes[-1][name] = (key, kind)
            return key
        def lookup(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            raise ValueError("unknown BEAM assignment " + name)
        def get(key):
            return f"Process.get(:{key})" if elixir else f"get({key})"
        def put(key, val):
            return f"Process.put(:{key}, {val})" if elixir else f"put({key}, {val})"
        def sequence(items):
            return ("\n" if elixir else ",\n").join(items + [" :ok" if elixir else "ok"])
        def parse_block():
            nonlocal pos
            statements = []
            while pos < len(source):
                line = source[pos]
                if line in ("end", "else"):
                    break
                pos += 1
                m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
                if m:
                    _, name, size = m.groups()
                    size = expr(size)
                    key = declare(name, "array")
                    arr = (f":atomics.new(max(1, {size}), signed: true)" if elixir else
                           f"atomics:new(max(1, {size}), [{{signed, true}}])")
                    statements.append(put(key, arr))
                    continue
                m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if m:
                    name, start, stop = m.groups()
                    start = expr(start)
                    scopes.append({})
                    key = declare(name, "scalar")
                    statements.append(put(key, start))
                    test = f"({get(key)} < {expr(stop)})"
                    body = parse_block()
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed BEAM for")
                    pos += 1
                    body.append(put(key, f"({get(key)} + 1)"))
                    scopes.pop()
                    if elixir:
                        statements.append(f"loop(fn -> {test} end, fn ->\n{pad(sequence(body))}\nend)")
                    else:
                        statements.append(f"loop(fun() -> {test} end, fun() ->\n{pad(sequence(body))}\nend)")
                    continue
                m = re.fullmatch(r"(if|while)\s+(.+)", line)
                if m:
                    kind, condition = m.groups()
                    condition = expr(condition)
                    scopes.append({})
                    body = parse_block()
                    scopes.pop()
                    if kind == "if":
                        other = []
                        if pos < len(source) and source[pos] == "else":
                            pos += 1
                            scopes.append({})
                            other = parse_block()
                            scopes.pop()
                        if elixir:
                            statements.append(f"if {condition} do\n{pad(sequence(body))}\nelse\n{pad(sequence(other))}\nend")
                        else:
                            statements.append(f"case {condition} of\ntrue ->\n{pad(sequence(body))};\nfalse ->\n{pad(sequence(other))}\nend")
                    elif elixir:
                        statements.append(f"loop(fn -> {condition} end, fn ->\n{pad(sequence(body))}\nend)")
                    else:
                        statements.append(f"loop(fun() -> {condition} end, fun() ->\n{pad(sequence(body))}\nend)")
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed BEAM block")
                    pos += 1
                    continue
                if line.startswith("return "):
                    val = expr(line[7:])
                    statements.append(f"throw({{:result, {val}}})" if elixir else f"throw({{result, {val}}})")
                elif line.startswith("let "):
                    name, val = line[4:].split("=", 1)
                    val = expr(val.strip())
                    statements.append(put(declare(name.strip(), "scalar"), val))
                else:
                    left, right = line.split("=", 1)
                    left, right = left.strip(), right.strip()
                    val = expr(right)
                    sub = re.fullmatch(r"(\w+)\[(.+)\]", left)
                    if sub:
                        key, kind = lookup(sub.group(1))
                        if kind != "array":
                            raise ValueError("expected BEAM array")
                        idx = f"({expr(sub.group(2))} + 1)"
                        statements.append(f":atomics.put({get(key)}, {idx}, {val})" if elixir else
                                          f"atomics:put({get(key)}, {idx}, {val})")
                    else:
                        key, kind = lookup(left)
                        statements.append(put(key, val))
            return statements
        body = parse_block()
        if pos != len(source):
            raise ValueError("unexpected BEAM end")
        if elixir:
            lines.extend([f"  defp e_{item['id']}(n) do", "    try do",
                          pad(pad(pad(sequence(body)))), "    catch", "      {:result, result} -> result",
                          "    end", "  end"])
        else:
            lines.extend([f"e_{item['id']}(N) ->", "  try", pad(pad(sequence(body))),
                          "  catch throw:{result, Result} -> Result end."])
    if elixir:
        lines.extend(["  def main([event, size]) do", "    n = String.to_integer(size)",
                      "    result = case event do"])
        lines.extend(f'      "{x["id"]}" -> e_{x["id"]}(n)' for x in algorithms)
        lines.extend(['      _ -> raise "unknown event"', "    end", "    IO.puts(result)", "  end", "end", ""])
    else:
        lines.extend(["main() ->", "  [Event, Size] = init:get_plain_arguments(),",
                      "  N = list_to_integer(Size),", "  Result = case Event of"])
        lines.extend(f'    "{x["id"]}" -> e_{x["id"]}(N);' for x in algorithms)
        lines.extend(['    _ -> error(unknown_event)', "  end,", '  io:format("~B~n", [Result]), halt().', ""])
    return "\n".join(lines)



def ada_expression(node, scopes):
    def value(n):
        return ada_expression(n, scopes)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "N"
        for scope in reversed(scopes):
            if node.id in scope:
                return scope[node.id]
        raise ValueError("unknown Ada variable " + node.id)
    if isinstance(node, ast.Subscript):
        return f"{value(node.value)}({value(node.slice)})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"mod"}.get(type(node.op))
        if op:
            return f"({value(node.left)} {op} {value(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({value(node.args[0])} / {value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"/=", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({value(node.left)} {op} {value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " and then " if isinstance(node.op, ast.And) else " or else "
        return "(" + op.join(value(v) for v in node.values) + ")"
    raise ValueError("unsupported Ada expression: " + ast.dump(node))

def render_ada():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    def pad(s):
        return "\n".join("   " + line for line in s.splitlines())
    lines = ["with Ada.Command_Line; use Ada.Command_Line;",
             "with Ada.Text_IO; use Ada.Text_IO;",
             "with Ada.Strings; with Ada.Strings.Fixed;",
             "procedure Championship is",
             "   type Vec is array (Integer range <>) of Integer;"]
    for item in algorithms:
        serial = 0
        scopes = [{}]
        source = [x.strip() for x in item["body"].splitlines() if x.strip()]
        pos = 0
        def expr(s):
            return ada_expression(parse_dsl_expression(s), scopes)
        def declare(name):
            nonlocal serial
            serial += 1
            key = f"V_{name}_{serial}"
            scopes[-1][name] = key
            return key
        def block():
            nonlocal pos
            statements = []
            while pos < len(source):
                line = source[pos]
                if line in ("end", "else"):
                    break
                pos += 1
                m = re.fullmatch(r"(array|byte|let)\s+(\w+)\s+(.+)", line)
                if m:
                    kind, name, rest = m.groups()
                    if kind == "let":
                        if not rest.startswith("="):
                            raise ValueError("invalid Ada declaration")
                        value = expr(rest[1:].strip())
                    else:
                        value = expr(rest)
                    scopes.append({})
                    key = declare(name)
                    decl = (f"{key} : Integer := {value};" if kind == "let" else
                            f"{key} : Vec(0 .. {value} - 1) := (others => 0);")
                    rest_block = block()
                    scopes.pop()
                    statements.append("declare\n" + pad(decl) + "\nbegin\n" +
                                      pad("\n".join(rest_block or ["null;"])) + "\nend;")
                    break
                m = re.fullmatch(r"let\s+(\w+)\s*=\s*(.+)", line)
                if m:
                    name, value = m.groups()
                    value = expr(value)
                    scopes.append({})
                    key = declare(name)
                    rest_block = block()
                    scopes.pop()
                    statements.append(f"declare\n   {key} : Integer := {value};\nbegin\n" +
                                      pad("\n".join(rest_block or ["null;"])) + "\nend;")
                    break
                m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if m:
                    name, start, stop = m.groups()
                    start, stop = expr(start), expr(stop)
                    scopes.append({})
                    key = declare(name)
                    body = block()
                    scopes.pop()
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed Ada for")
                    pos += 1
                    statements.append(f"for {key} in {start} .. {stop} - 1 loop\n" +
                                      pad("\n".join(body or ["null;"])) + "\nend loop;")
                    continue
                m = re.fullmatch(r"(if|while)\s+(.+)", line)
                if m:
                    kind, condition = m.groups()
                    condition = expr(condition)
                    scopes.append({})
                    body = block()
                    scopes.pop()
                    if kind == "if":
                        out = f"if {condition} then\n" + pad("\n".join(body or ["null;"]))
                        if pos < len(source) and source[pos] == "else":
                            pos += 1
                            scopes.append({})
                            other = block()
                            scopes.pop()
                            out += "\nelse\n" + pad("\n".join(other or ["null;"]))
                        out += "\nend if;"
                    else:
                        out = f"while {condition} loop\n" + pad("\n".join(body or ["null;"])) + "\nend loop;"
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed Ada block")
                    pos += 1
                    statements.append(out)
                    continue
                if line.startswith("return "):
                    statements.append(f"return {expr(line[7:])};")
                else:
                    left, right = line.split("=", 1)
                    statements.append(f"{expr(left.strip())} := {expr(right.strip())};")
            return statements
        body = block()
        if pos != len(source):
            raise ValueError("unexpected Ada end")
        lines.extend([f"   function E_{item['id']} (N : Integer) return Integer is",
                      "   begin", pad(pad("\n".join(body))), "      raise Program_Error;",
                      f"   end E_{item['id']};"])
    lines.extend(["   N : constant Integer := Integer'Value(Argument(2));", "   R : Integer;", "begin"])
    for i, item in enumerate(algorithms):
        kw = "if" if i == 0 else "elsif"
        lines.extend([f'   {kw} Argument(1) = "{item["id"]}" then', f"      R := E_{item['id']}(N);"])
    lines.extend(["   else", "      raise Program_Error with \"unknown event\";", "   end if;",
                  "   Put_Line(Ada.Strings.Fixed.Trim(Integer'Image(R), Ada.Strings.Both));",
                  "end Championship;", ""])
    return "\n".join(lines)


def render_racket():
    source = render_scheme()
    original = "(define args (cdr (command-line)))"
    if source.count(original) != 1:
        raise ValueError("Scheme command-line changed; review Racket adapter")
    return "#lang racket/base\n" + source.replace(original,
        "(define args (vector->list (current-command-line-arguments)))")


def forth_expression(node, scopes):
    def value(n):
        return forth_expression(n, scopes)
    def lookup(name):
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        raise ValueError("unknown Forth variable " + name)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "input-n @" if node.id == "n" else lookup(node.id)[0] + " @"
    if isinstance(node, ast.Subscript):
        key, kind = lookup(node.value.id)
        if kind != "array":
            raise ValueError("expected Forth array")
        return f"{value(node.slice)} cells {key} @ + @"
    if isinstance(node, ast.BinOp):
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"modp"}.get(type(node.op))
        if op:
            return f"{value(node.left)} {value(node.right)} {op}"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"{value(node.args[0])} {value(node.args[1])} divi"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"<>", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"{value(node.left)} {value(node.comparators[0])} {op}"
    if isinstance(node, ast.BoolOp):
        parts = [value(v) for v in node.values]
        result = parts[-1]
        for part in reversed(parts[:-1]):
            result = (f"{part} if {result} else false then" if isinstance(node.op, ast.And)
                      else f"{part} if true else {result} then")
        return result
    raise ValueError("unsupported Forth expression: " + ast.dump(node))

def render_forth():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["variable input-n", "2variable event-arg",
             ": divi ( a b -- q ) >r s>d r> sm/rem nip ;",
             ": modp ( a b -- r ) >r r@ mod r@ + r> mod ;"]
    for item in algorithms:
        scopes, blocks, declarations, arrays = [{}], [], [], []
        serial = 0
        body = []
        def expr(text):
            return forth_expression(parse_dsl_expression(text), scopes)
        def declare(name, kind):
            nonlocal serial
            serial += 1
            key = f"v_{item['id']}_{serial}"
            scopes[-1][name] = (key, kind)
            declarations.append("variable " + key)
            if kind == "array":
                arrays.append(key)
            return key
        def lookup(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            raise ValueError("unknown Forth assignment " + name)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, key = blocks.pop()
                if kind == "for":
                    body.extend([f"1 {key} +!", "repeat"])
                elif kind == "while":
                    body.append("repeat")
                else:
                    body.append("then")
                scopes.pop()
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                body.append("else")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                size = expr(size)
                key = declare(name, "array")
                body.extend([f"{key} @ ?dup if free throw then",
                             f"{size} cells allocate throw dup {size} cells erase {key} !"])
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name, "scalar")
                body.extend([f"{start} {key} !", f"begin {key} @ {expr(stop)} < while"])
                blocks.append(("for", key))
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, cond = m.groups()
                condition = expr(cond)
                body.append(f"{condition} if" if kind == "if" else f"begin {condition} while")
                scopes.append({})
                blocks.append((kind, None))
                continue
            if line.startswith("return "):
                body.append(expr(line[7:]) + " exit")
            elif line.startswith("let "):
                name, val = line[4:].split("=", 1)
                val = expr(val.strip())
                key = declare(name.strip(), "scalar")
                body.append(f"{val} {key} !")
            else:
                left, right = line.split("=", 1)
                val = expr(right.strip())
                left = left.strip()
                m = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if m:
                    key, kind = lookup(m.group(1))
                    if kind != "array":
                        raise ValueError("expected Forth array")
                    body.append(f"{val} {expr(m.group(2))} cells {key} @ + !")
                else:
                    key, kind = lookup(left)
                    body.append(f"{val} {key} !")
        if blocks:
            raise ValueError("unclosed Forth block")
        lines.extend(declarations)
        lines.append(f": e_{item['id']}")
        lines.extend("  " + x for x in body)
        lines.extend(['  true abort" missing return" ;',
                      f": run_{item['id']}"])
        lines.extend(f"  0 {key} !" for key in arrays)
        lines.append(f"  e_{item['id']}")
        lines.extend(f"  {key} @ ?dup if free throw then" for key in arrays)
        lines.append("  ;")
    lines.append(": dispatch")
    lines.extend(f'  event-arg 2@ s" {x["id"]}" compare 0= if run_{x["id"]} exit then' for x in algorithms)
    lines.extend(['  true abort" unknown event" ;',
                  ': read-size next-arg s>number? 0= abort" invalid size" drop input-n ! ;',
                  "next-arg event-arg 2! read-size",
                  "dispatch 0 .r cr bye", ""])
    return "\n".join(lines)


def octave_expression(node, scopes):
    def value(n):
        return octave_expression(n, scopes)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "n"
        for scope in reversed(scopes):
            if node.id in scope:
                return scope[node.id]
        raise ValueError("unknown Octave variable " + node.id)
    if isinstance(node, ast.Subscript):
        return f"{value(node.value)}(({value(node.slice)}) + 1)"
    if isinstance(node, ast.BinOp):
        a, b = value(node.left), value(node.right)
        if isinstance(node.op, ast.Mod):
            return f"mod({a}, {b})"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"fix(({value(node.args[0])}) / ({value(node.args[1])}))"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"==", ast.NotEq:"~=", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({value(node.left)} {op} {value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(value(v) for v in node.values) + ")"
    raise ValueError("unsupported Octave expression: " + ast.dump(node))

def render_octave():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["1;"]
    for item in algorithms:
        lines.append(f"function result = e_{item['id']}(n)")
        scopes, blocks, serial, indent = [{}], [], 0, 1
        def expr(s):
            return octave_expression(parse_dsl_expression(s), scopes)
        def declare(name):
            nonlocal serial
            serial += 1
            key = f"v_{name}_{serial}"
            scopes[-1][name] = key
            return key
        def emit(s):
            lines.append("  " * indent + s)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, key = blocks.pop()
                if kind == "for":
                    emit(f"{key} = {key} + 1;")
                scopes.pop()
                indent -= 1
                emit("end")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                lines.append("  " * (indent - 1) + "else")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                size = expr(size)
                emit(f"{declare(name)} = zeros(1, {size});")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name)
                emit(f"{key} = {start};")
                emit(f"while {key} < {expr(stop)}")
                blocks.append(("for", key))
                indent += 1
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, condition = m.groups()
                emit(f"{kind} {expr(condition)}")
                scopes.append({})
                blocks.append((kind, None))
                indent += 1
                continue
            if line.startswith("return "):
                emit(f"result = {expr(line[7:])};")
                emit("return;")
            elif line.startswith("let "):
                name, val = line[4:].split("=", 1)
                val = expr(val.strip())
                emit(f"{declare(name.strip())} = {val};")
            else:
                left, right = line.split("=", 1)
                emit(f"{expr(left.strip())} = {expr(right.strip())};")
        if blocks:
            raise ValueError("unclosed Octave block")
        lines.extend(["endfunction", ""])
    lines.extend(["args = argv();", "n = str2double(args{2});", "switch args{1}"])
    lines.extend(f"  case '{x['id']}', result = e_{x['id']}(n);" for x in algorithms)
    lines.extend(["  otherwise, error('unknown event');", "endswitch", "printf('%.0f\\n', result);", ""])
    return "\n".join(lines)

def crystal_expression(node, scopes):
    def value(n):
        return crystal_expression(n, scopes)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return f"{node.value}_i64"
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "n"
        for scope in reversed(scopes):
            if node.id in scope:
                return scope[node.id]
        raise ValueError("unknown Crystal variable " + node.id)
    if isinstance(node, ast.Subscript):
        return f"{value(node.value)}[{value(node.slice)}]"
    if isinstance(node, ast.BinOp):
        a, b = value(node.left), value(node.right)
        if isinstance(node.op, ast.Mod):
            return f"({a} % {b})"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({value(node.args[0])}).tdiv({value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"==", ast.NotEq:"!=", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({value(node.left)} {op} {value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "(" + op.join(value(v) for v in node.values) + ")"
    raise ValueError("unsupported Crystal expression: " + ast.dump(node))


def render_crystal():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = []
    for item in algorithms:
        lines.append(f"def e_{item['id']}(n : Int64) : Int64")
        scopes, blocks, serial, indent = [{}], [], 0, 1
        def expr(s):
            return crystal_expression(parse_dsl_expression(s), scopes)
        def declare(name):
            nonlocal serial
            serial += 1
            key = f"v_{name}_{serial}"
            scopes[-1][name] = key
            return key
        def emit(s):
            lines.append("  " * indent + s)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, key = blocks.pop()
                if kind == "for":
                    emit(f"{key} += 1_i64")
                scopes.pop()
                indent -= 1
                emit("end")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                lines.append("  " * (indent - 1) + "else")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                size = expr(size)
                emit(f"{declare(name)} = Array(Int64).new({size}, 0_i64)")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name)
                emit(f"{key} = {start}")
                emit(f"while {key} < {expr(stop)}")
                blocks.append(("for", key))
                indent += 1
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, condition = m.groups()
                emit(f"{kind} {expr(condition)}")
                scopes.append({})
                blocks.append((kind, None))
                indent += 1
                continue
            if line.startswith("return "):
                emit(f"return {expr(line[7:])}")
            elif line.startswith("let "):
                name, val = line[4:].split("=", 1)
                val = expr(val.strip())
                emit(f"{declare(name.strip())} = {val}")
            else:
                left, right = line.split("=", 1)
                emit(f"{expr(left.strip())} = {expr(right.strip())}")
        if blocks:
            raise ValueError("unclosed Crystal block")
        lines.extend(["end", ""])
    lines.extend(["n = ARGV[1].to_i64", "result = case ARGV[0]"])
    lines.extend(f'when "{x["id"]}" then e_{x["id"]}(n)' for x in algorithms)
    lines.extend(['else raise "unknown event"', "end", "puts result", ""])
    return "\n".join(lines)



def extra_expr(node, scopes, target):
    def val(n):
        return extra_expr(n, scopes, target)
    def lookup(name):
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        raise ValueError("unknown variable: " + name)
    ps = target == "powershell"
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return ("$n" if ps else "$n") if node.id == "n" else lookup(node.id)[0]
    if isinstance(node, ast.Subscript):
        key, kind = lookup(node.value.id)
        if kind != "array":
            raise ValueError("expected array")
        return f"{key}[({val(node.slice)})]"
    if isinstance(node, ast.BinOp):
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"%"}.get(type(node.op))
        if op:
            return f"({val(node.left)} {op} {val(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        a, b = val(node.args[0]), val(node.args[1])
        return (f"([long][math]::Truncate(([double]({a})) / ([double]({b}))))" if ps
                else f"({a} div {b})")
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        ops = ({ast.Eq:"-eq", ast.NotEq:"-ne", ast.Lt:"-lt", ast.LtE:"-le",
                ast.Gt:"-gt", ast.GtE:"-ge"} if ps else
               {ast.Eq:"==", ast.NotEq:"!=", ast.Lt:"<", ast.LtE:"<=",
                ast.Gt:">", ast.GtE:">="})
        op = ops.get(type(node.ops[0]))
        if op:
            return f"({val(node.left)} {op} {val(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = ((" -and " if isinstance(node.op, ast.And) else " -or ") if ps else
              (" && " if isinstance(node.op, ast.And) else " || "))
        return "(" + op.join(val(v) for v in node.values) + ")"
    raise ValueError("unsupported expression: " + ast.dump(node))

def render_extra(target):
    ps = target == "powershell"
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = (["param([string]$eventName, [long]$n)", "$ErrorActionPreference = 'Stop'"] if ps else [])
    for item in algorithms:
        lines.append(f"function e_{item['id']} {{" if ps else f"sub e_{item['id']}(Int $n --> Int) {{")
        if ps:
            lines.append("    param([long]$n)")
        scopes, blocks, serial, indent = [{}], [], 0, 1
        def expr(s):
            return extra_expr(parse_dsl_expression(s), scopes, target)
        def declare(name, kind):
            nonlocal serial
            serial += 1
            key = (("$" if ps or kind == "scalar" else "@") + f"v_{name}_{serial}")
            scopes[-1][name] = (key, kind)
            return key
        def emit(s):
            lines.append("    " * indent + s)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                blocks.pop()
                scopes.pop()
                indent -= 1
                emit("}")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                lines.append("    " * (indent - 1) + "} else {")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                size = expr(size)
                key = declare(name, "array")
                emit(f"{key} = [long[]]::new([int]({size}))" if ps else f"my {key} = 0 xx ({size});")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name, "scalar")
                stop = expr(stop)
                emit(f"for ({key} = {start}; {key} -lt {stop}; {key}++) {{" if ps else
                     f"loop (my {key} = {start}; {key} < {stop}; {key}++) {{")
                blocks.append("for")
                indent += 1
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, condition = m.groups()
                emit(f"{kind} ({expr(condition)}) {{")
                scopes.append({})
                blocks.append(kind)
                indent += 1
                continue
            if line.startswith("return "):
                emit(f"return [long]({expr(line[7:])})" if ps else f"return {expr(line[7:])};")
            elif line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expr(value.strip())
                key = declare(name.strip(), "scalar")
                emit(f"{key} = {value}" if ps else f"my {key} = {value};")
            else:
                left, right = line.split("=", 1)
                emit(f"{expr(left.strip())} = {expr(right.strip())}" + ("" if ps else ";"))
        if blocks:
            raise ValueError("unclosed block: " + item["id"])
        lines.extend(["}", ""])
    if ps:
        lines.append("$result = switch ($eventName) {")
        lines.extend(f"    '{x['id']}' {{ e_{x['id']} $n; break }}" for x in algorithms)
        lines.extend(["    default { throw 'unknown event' }", "}", "Write-Output $result", ""])
    else:
        lines.extend(["my $n = @*ARGS[1].Int;", "given @*ARGS[0] {"])
        lines.extend(f"    when '{x['id']}' {{ say e_{x['id']}($n) }}" for x in algorithms)
        lines.extend(['    default { die "unknown event" }', "}", ""])
    return "\n".join(lines)


def algol_expression(node, scopes):
    def val(n):
        return algol_expression(n, scopes)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "n"
        for scope in reversed(scopes):
            if node.id in scope:
                return scope[node.id]
        raise ValueError("unknown Algol variable " + node.id)
    if isinstance(node, ast.Subscript):
        return f"{val(node.value)}[{val(node.slice)}]"
    if isinstance(node, ast.BinOp):
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"MOD"}.get(type(node.op))
        if op:
            return f"((({val(node.left)} MOD {val(node.right)}) + {val(node.right)}) MOD {val(node.right)})" if isinstance(node.op, ast.Mod) else f"({val(node.left)} {op} {val(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({val(node.args[0])} OVER {val(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"/=", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({val(node.left)} {op} {val(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        parts = [val(v) for v in node.values]
        result = parts[-1]
        for part in reversed(parts[:-1]):
            result = (f"(IF {part} THEN {result} ELSE FALSE FI)" if isinstance(node.op, ast.And)
                      else f"(IF {part} THEN TRUE ELSE {result} FI)")
        return result
    raise ValueError("unsupported Algol expression: " + ast.dump(node))

def render_algol():
    separator = ";\n"
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    def pad(s):
        return "\n".join("  " + line for line in s.splitlines())
    lines = []
    for index, item in enumerate(algorithms):
        scopes, serial, pos = [{}], 0, 0
        source = [x.strip() for x in item["body"].splitlines() if x.strip()]
        def expr(s):
            return algol_expression(parse_dsl_expression(s), scopes)
        def declare(name):
            nonlocal serial
            serial += 1
            key = f"v{serial}"
            scopes[-1][name] = key
            return key
        def block():
            nonlocal pos
            out = []
            while pos < len(source):
                line = source[pos]
                if line in ("end", "else"):
                    break
                pos += 1
                m = re.fullmatch(r"(array|byte|let)\s+(\w+)\s+(.+)", line)
                if m:
                    kind, name, rest = m.groups()
                    value = expr(rest[1:].strip() if kind == "let" else rest)
                    scopes.append({})
                    key = declare(name)
                    if kind == "let":
                        decl = f"INT {key} := {value};"
                        init = ""
                    else:
                        decl = f"REF [] INT {key} = HEAP [0 : {value} - 1] INT;"
                        init = f"FOR z{serial} FROM 0 TO {value} - 1 DO {key}[z{serial}] := 0 OD;\n"
                    rest_block = block()
                    scopes.pop()
                    out.append(f"BEGIN\n{pad(decl)}\n{pad(init + separator.join(rest_block))}\nEND")
                    break
                m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if m:
                    name, start, stop = m.groups()
                    start, stop = expr(start), expr(stop)
                    scopes.append({})
                    key = declare(name)
                    body = block()
                    scopes.pop()
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed Algol for")
                    pos += 1
                    prefix = f"FOR {key} FROM" if any(re.search(r"\b" + key + r"\b", part) for part in body) else "FROM"
                    body_text = "; ".join(body) or "SKIP"
                    out.append(f"{prefix} {start} TO {stop} - 1 DO\n{pad(body_text)}\nOD")
                    continue
                m = re.fullmatch(r"(if|while)\s+(.+)", line)
                if m:
                    kind, cond = m.groups()
                    cond = expr(cond)
                    scopes.append({})
                    body = block()
                    scopes.pop()
                    if kind == "if":
                        text = f"IF {cond} THEN\n{pad(separator.join(body))}"
                        if pos < len(source) and source[pos] == "else":
                            pos += 1
                            scopes.append({})
                            other = block()
                            scopes.pop()
                            text += f"\nELSE\n{pad(separator.join(other))}"
                        text += "\nFI"
                    else:
                        text = f"WHILE {cond} DO\n{pad(separator.join(body))}\nOD"
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed Algol block")
                    pos += 1
                    out.append(text)
                    continue
                if line.startswith("return "):
                    out.append(f"answer := {expr(line[7:])}; GO TO done")
                else:
                    left, right = line.split("=", 1)
                    out.append(f"{expr(left.strip())} := {expr(right.strip())}")
            return out
        body = block()
        if pos != len(source):
            raise ValueError("unexpected Algol end")
        lines.append(f"PROC e{index} = (INT n) INT: (\n  INT answer := 0;\n" +
                     pad(";\n".join(body) + ";") + "\n  done: answer\n);")
    lines.extend(["PROC printnat = (INT v) VOID: (",
                  '  IF v >= 10 THEN printnat(v OVER 10) FI;',
                  '  print(REPR (ABS "0" + v MOD 10))', ");",
                  "STRING ns = argv(5);", "INT inputsize := 0;",
                  'FOR i FROM LWB ns TO UPB ns DO inputsize := inputsize * 10 + ABS ns[i] - ABS "0" OD;',
                  "INT result := 0;"])
    for i, item in enumerate(algorithms):
        lines.append(f'{"IF" if i == 0 else "ELIF"} argv(4) = "{item["id"]}" THEN result := e{i}(inputsize)')
    lines.extend(["ELSE stop FI;", 'IF result < 0 THEN print("-"); result := -result FI;',
                  "printnat(result); print(newline)", ""])
    return "\n".join(lines)




def render_prolog():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = [
        ":- set_prolog_flag(unknown, error).",
        "arr_new(K, N) :- Pages is max(1, (N+1023)//1024), functor(A, vec, Pages),",
        "    forall(between(1, Pages, I), (functor(P, page, 1024),",
        "      forall(between(1, 1024, J), nb_setarg(J, P, 0)), nb_setarg(I, A, P))), nb_setval(K, A).",
        "arr_get(K, I, V) :- nb_getval(K, A), P is I//1024+1, J is I mod 1024+1, arg(P,A,Page), arg(J,Page,V).",
        "arr_set(K, I, V) :- nb_getval(K, A), P is I//1024+1, J is I mod 1024+1, arg(P,A,Page), nb_setarg(J,Page,V).",
        "loop(C, B) :- copy_term(C-B, C1-B1), (call(C1) -> call(B1), loop(C,B) ; true).",
        ""]
    def pad(s):
        return "\n".join("  " + x for x in s.splitlines())
    for item in algorithms:
        scopes, serial = [{}], 0
        source = [x.strip() for x in item["body"].splitlines() if x.strip()]
        pos = 0
        def fresh():
            nonlocal serial
            serial += 1
            return f"T{serial}"
        def declare(name, kind):
            nonlocal serial
            serial += 1
            key = f"v_{item['id']}_{serial}"
            scopes[-1][name] = (key, kind)
            return key
        def lookup(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            raise ValueError("unknown Prolog variable " + name)
        def expr_node(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, int):
                return [], str(node.value)
            if isinstance(node, ast.Name):
                if node.id == "n":
                    return [], "N"
                key, kind = lookup(node.id)
                if kind != "scalar":
                    raise ValueError("expected scalar")
                v = fresh()
                return [f"nb_getval({key}, {v})"], v
            if isinstance(node, ast.Subscript):
                key, kind = lookup(node.value.id)
                goals, index = expr_node(node.slice)
                i, v = fresh(), fresh()
                return goals + [f"{i} is {index}", f"arr_get({key}, {i}, {v})"], v
            if isinstance(node, ast.BinOp):
                ga, a = expr_node(node.left)
                gb, b = expr_node(node.right)
                op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"mod"}.get(type(node.op))
                if op:
                    return ga + gb, f"({a} {op} {b})"
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
                ga, a = expr_node(node.args[0])
                gb, b = expr_node(node.args[1])
                return ga + gb, f"({a} // {b})"
            raise ValueError("unsupported Prolog arithmetic " + ast.dump(node))
        def expr(s):
            return expr_node(parse_dsl_expression(s))
        def condition(node):
            if isinstance(node, ast.BoolOp):
                parts = [condition(x) for x in node.values]
                result = parts[-1]
                for part in reversed(parts[:-1]):
                    result = (f"(({part}) -> ({result}) ; fail)" if isinstance(node.op, ast.And)
                              else f"(({part}) -> true ; ({result}))")
                return result
            if isinstance(node, ast.Compare) and len(node.ops) == 1:
                ga, a = expr_node(node.left)
                gb, b = expr_node(node.comparators[0])
                op = {ast.Eq:"=:=", ast.NotEq:"=\\=", ast.Lt:"<", ast.LtE:"=<",
                      ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
                if op:
                    return "(" + ", ".join(ga + gb + [f"{a} {op} {b}"]) + ")"
            raise ValueError("unsupported Prolog condition " + ast.dump(node))
        def sequence(goals):
            return ",\n".join(goals or ["true"])
        def block():
            nonlocal pos
            out = []
            while pos < len(source):
                line = source[pos]
                if line in ("end", "else"):
                    break
                pos += 1
                m = re.fullmatch(r"(array|byte|let)\s+(\w+)\s+(.+)", line)
                if m:
                    kind, name, rest = m.groups()
                    goals, value = expr(rest[1:].strip() if kind == "let" else rest)
                    tmp = fresh()
                    out.extend(goals + [f"{tmp} is {value}"])
                    key = declare(name, "scalar" if kind == "let" else "array")
                    out.append(f"nb_setval({key}, {tmp})" if kind == "let" else f"arr_new({key}, {tmp})")
                    continue
                m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                if m:
                    name, start, stop = m.groups()
                    goals, value = expr(start)
                    tmp = fresh()
                    out.extend(goals + [f"{tmp} is {value}"])
                    scopes.append({})
                    key = declare(name, "scalar")
                    out.append(f"nb_setval({key}, {tmp})")
                    test_goals, test_value = expr(stop)
                    t = fresh()
                    test = sequence(test_goals + [f"nb_getval({key}, {t})", f"{t} < {test_value}"])
                    body = block()
                    u, v = fresh(), fresh()
                    body.extend([f"nb_getval({key}, {u})", f"{v} is {u}+1", f"nb_setval({key}, {v})"])
                    scopes.pop()
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed Prolog for")
                    pos += 1
                    out.append(f"loop(({test}), (\n{pad(sequence(body))}\n))")
                    continue
                m = re.fullmatch(r"(if|while)\s+(.+)", line)
                if m:
                    kind, cond = m.groups()
                    test = condition(parse_dsl_expression(cond))
                    scopes.append({})
                    body = block()
                    scopes.pop()
                    if kind == "if":
                        other = []
                        if pos < len(source) and source[pos] == "else":
                            pos += 1
                            scopes.append({})
                            other = block()
                            scopes.pop()
                        out.append(f"(({test}) -> (\n{pad(sequence(body))}\n) ; (\n{pad(sequence(other))}\n))")
                    else:
                        out.append(f"loop(({test}), (\n{pad(sequence(body))}\n))")
                    if pos >= len(source) or source[pos] != "end":
                        raise ValueError("unclosed Prolog block")
                    pos += 1
                    continue
                if line.startswith("return "):
                    goals, value = expr(line[7:])
                    tmp = fresh()
                    out.extend(goals + [f"{tmp} is {value}", f"throw(result({tmp}))"])
                else:
                    left, right = line.split("=", 1)
                    left = left.strip()
                    goals, value = expr(right.strip())
                    tmp = fresh()
                    out.extend(goals + [f"{tmp} is {value}"])
                    sub = re.fullmatch(r"(\w+)\[(.+)\]", left)
                    if sub:
                        key, _ = lookup(sub.group(1))
                        goals, index = expr(sub.group(2))
                        i = fresh()
                        out.extend(goals + [f"{i} is {index}", f"arr_set({key}, {i}, {tmp})"])
                    else:
                        key, _ = lookup(left)
                        out.append(f"nb_setval({key}, {tmp})")
            return out
        body = block()
        if pos != len(source):
            raise ValueError("unexpected Prolog end")
        lines.extend([f"e_{item['id']}(N, R) :- catch((", pad(sequence(body + ["throw(missing_return)"])),
                      "  ), result(R), true).", ""])
    lines.extend(["main :- current_prolog_flag(argv, [Event, Size]), atom_number(Size, N),",
                  "  dispatch(Event, N, R), format('~d~n', [R]).", ""])
    for item in algorithms:
        lines.append(f"dispatch('{item['id']}', N, R) :- !, e_{item['id']}(N, R).")
    lines.extend(["dispatch(_, _, _) :- throw(unknown_event).", ""])
    return "\n".join(lines)



def rexx_expr(node, scopes):
    def val(n):
        return rexx_expr(n, scopes)
    def lookup(name):
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        raise ValueError("unknown REXX variable " + name)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else lookup(node.id)[0]
    if isinstance(node, ast.Subscript):
        key, kind = lookup(node.value.id)
        return f"value('{key.upper()}.' || ({val(node.slice)}))"
    if isinstance(node, ast.BinOp):
        a, b = val(node.left), val(node.right)
        if isinstance(node.op, ast.Mod):
            return f"modp({a}, {b})"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({val(node.args[0])} % {val(node.args[1])})"
    raise ValueError("unsupported REXX expression " + ast.dump(node))

def render_rexx():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = ["numeric digits 18", "parse arg event n", "select"]
    lines.extend(f"  when event = '{x['id']}' then answer = e_{x['id']}(n)" for x in algorithms)
    lines.extend(["  otherwise exit 2", "end", "say answer", "exit 0", "",
                  "modp: procedure", "  parse arg a, b", "  return ((a // b) + b) // b", ""])
    for item in algorithms:
        lines.extend([f"e_{item['id']}: procedure", "  parse arg n", "  numeric digits 18"])
        scopes, blocks, serial, indent = [{}], [], 0, 1
        def emit(s):
            lines.append("  " * indent + s)
        def expr(s):
            return rexx_expr(parse_dsl_expression(s), scopes)
        def fresh():
            nonlocal serial
            serial += 1
            return f"v_{serial}"
        def declare(name, kind):
            key = fresh()
            scopes[-1][name] = (key, kind)
            return key
        def lookup(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            raise ValueError("unknown REXX assignment " + name)
        def cond(node):
            if isinstance(node, ast.BoolOp):
                result = cond(node.values[0])
                for part in node.values[1:]:
                    emit(f"if {result} then do" if isinstance(node.op, ast.And) else f"if \\ {result} then do")
                    result2 = cond(part)
                    emit(f"{result} = {result2}")
                    emit("end")
                return result
            if isinstance(node, ast.Compare) and len(node.ops) == 1:
                op = {ast.Eq:"=", ast.NotEq:"\\=", ast.Lt:"<", ast.LtE:"<=",
                      ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
                if op:
                    key = fresh()
                    emit(f"{key} = ({rexx_expr(node.left, scopes)} {op} {rexx_expr(node.comparators[0], scopes)})")
                    return key
            raise ValueError("unsupported REXX condition")
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, key = blocks.pop()
                if kind == "for":
                    emit(f"{key} = {key} + 1")
                scopes.pop()
                indent -= 1
                emit("end")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                lines.append("  " * (indent - 1) + "end; else do")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                key = declare(name, "array")
                emit(f"{key}. = 0")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name, "scalar")
                stop = expr(stop)
                emit(f"{key} = {start}")
                emit("do forever")
                indent += 1
                emit(f"if {key} >= {stop} then leave")
                blocks.append(("for", key))
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, condition = m.groups()
                if kind == "while":
                    emit("do forever")
                    indent += 1
                    result = cond(parse_dsl_expression(condition))
                    emit(f"if \\ {result} then leave")
                else:
                    result = cond(parse_dsl_expression(condition))
                    emit(f"if {result} then do")
                    indent += 1
                scopes.append({})
                blocks.append((kind, None))
                continue
            if line.startswith("return "):
                emit(f"return {expr(line[7:])}")
            elif line.startswith("let "):
                name, value = line[4:].split("=", 1)
                value = expr(value.strip())
                emit(f"{declare(name.strip(), 'scalar')} = {value}")
            else:
                left, right = line.split("=", 1)
                left, right = left.strip(), expr(right.strip())
                m = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if m:
                    key, _ = lookup(m.group(1))
                    emit(f"unused = value('{key.upper()}.' || ({expr(m.group(2))}), {right})")
                else:
                    emit(f"{lookup(left)[0]} = {right}")
        if blocks:
            raise ValueError("unclosed REXX block")
        lines.extend(["  return", ""])
    return "\n".join(lines)



def render_cobol():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    declarations = ["01 event-name pic x(64).", "01 input-text pic x(32).",
                    "01 input-n pic s9(18) comp-5.", "01 answer pic s9(18) comp-5.",
                    "01 printable pic -(18)9."]
    paragraphs = []
    for number, item in enumerate(algorithms):
        scopes, blocks, arrays, body = [{}], [], [], []
        serial, indent = 0, 1
        def fresh():
            nonlocal serial
            serial += 1
            return f"v-{number}-{serial}"
        def declare(name, kind):
            key = fresh()
            scopes[-1][name] = (key, kind)
            return key
        def lookup(name):
            for scope in reversed(scopes):
                if name in scope:
                    return scope[name]
            raise ValueError("unknown COBOL variable " + name)
        def emit(s):
            body.append("    " * indent + s)
        def value(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, int):
                return str(node.value)
            if isinstance(node, ast.Name):
                return "input-n" if node.id == "n" else lookup(node.id)[0]
            if isinstance(node, ast.Subscript):
                key, kind = lookup(node.value.id)
                if kind != "array":
                    raise ValueError("expected COBOL array")
                return f"elem-{key} ({value(node.slice)} + 1)"
            if isinstance(node, ast.BinOp):
                a, b = value(node.left), value(node.right)
                if isinstance(node.op, ast.Mod):
                    return f"function mod ({a}, {b})"
                op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*"}.get(type(node.op))
                if op:
                    return f"({a} {op} {b})"
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
                return f"function integer-part (({value(node.args[0])}) / ({value(node.args[1])}))"
            raise ValueError("unsupported COBOL expression " + ast.dump(node))
        def expr(s):
            return value(parse_dsl_expression(s))
        def condition(node):
            if isinstance(node, ast.BoolOp):
                result = condition(node.values[0])
                for part in node.values[1:]:
                    emit(f"if {result} = " + ("1" if isinstance(node.op, ast.And) else "0"))
                    other = condition(part)
                    emit(f"move {other} to {result}")
                    emit("end-if")
                return result
            if isinstance(node, ast.Compare) and len(node.ops) == 1:
                op = {ast.Eq:"=", ast.NotEq:"not =", ast.Lt:"<", ast.LtE:"<=",
                      ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
                if op:
                    key = fresh()
                    declarations.append(f"01 {key} pic 9.")
                    emit(f"if {value(node.left)} {op} {value(node.comparators[0])}")
                    emit(f"    move 1 to {key}")
                    emit(f"else move 0 to {key} end-if")
                    return key
            raise ValueError("unsupported COBOL condition")
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, key = blocks.pop()
                if kind == "for":
                    emit(f"add 1 to {key}")
                scopes.pop()
                indent -= 1
                emit("end-if" if kind == "if" else "end-perform")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                body.append("    " * (indent - 1) + "else")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                size = expr(size)
                key = declare(name, "array")
                sizekey = fresh()
                declarations.extend([f"01 {sizekey} pic s9(18) comp-5.",
                    f"01 arr-{key} based.",
                    f"   02 elem-{key} pic s9(18) comp-5 occurs 1 to 1000001 depending on {sizekey}."])
                # The based group name is the scalar key used by cleanup.
                arrays.append((key, sizekey))
                emit(f"if address of arr-{key} not = null free arr-{key} end-if")
                emit(f"compute {sizekey} = function max (1, {size})")
                emit(f"if {sizekey} > 1000001 stop run returning 2 end-if")
                emit(f"allocate arr-{key}")
                emit(f"initialize arr-{key}")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name, "scalar")
                declarations.append(f"01 {key} pic s9(18) comp-5.")
                stop = expr(stop)
                emit(f"compute {key} = {start}")
                emit("perform until 1 = 2")
                indent += 1
                emit(f"if {key} >= {stop} exit perform end-if")
                blocks.append(("for", key))
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, cond = m.groups()
                if kind == "while":
                    emit("perform until 1 = 2")
                    indent += 1
                    flag = condition(parse_dsl_expression(cond))
                    emit(f"if {flag} = 0 exit perform end-if")
                else:
                    flag = condition(parse_dsl_expression(cond))
                    emit(f"if {flag} = 1")
                    indent += 1
                scopes.append({})
                blocks.append((kind, None))
                continue
            if line.startswith("return "):
                emit(f"compute answer = {expr(line[7:])}")
                emit(f"perform cleanup-{number}")
                emit("exit paragraph")
            elif line.startswith("let "):
                name, val = line[4:].split("=", 1)
                val = expr(val.strip())
                key = declare(name.strip(), "scalar")
                declarations.append(f"01 {key} pic s9(18) comp-5.")
                emit(f"compute {key} = {val}")
            else:
                left, right = line.split("=", 1)
                emit(f"compute {expr(left.strip())} = {expr(right.strip())}")
        if blocks:
            raise ValueError("unclosed COBOL block")
        paragraphs.extend([f"event-{number}."])
        paragraphs.extend(f"    set address of arr-{key} to null" for key, _ in arrays)
        paragraphs.extend(body + ["    stop run returning 2.", f"cleanup-{number}."])
        for key, _ in arrays:
            paragraphs.extend([f"    if address of arr-{key} not = null",
                               f"        free arr-{key}", f"        set address of arr-{key} to null",
                               "    end-if"])
        paragraphs.extend(["    .", ""])
    lines = ["identification division.", "program-id. championship.",
             "data division.", "working-storage section.", *declarations,
             "procedure division.", "    accept event-name from argument-value",
             "    accept input-text from argument-value",
             "    compute input-n = function numval (input-text)", "    evaluate event-name"]
    lines.extend(f'      when "{x["id"]}" perform event-{i}' for i, x in enumerate(algorithms))
    lines.extend(["      when other stop run returning 2", "    end-evaluate",
                  "    move answer to printable", "    display function trim (printable)",
                  "    stop run.", "", *paragraphs, "end program championship.", ""])
    return "\n".join(lines)



def icon_expression(node, scopes):
    def val(n):
        return icon_expression(n, scopes)
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        if node.id == "n":
            return "n"
        for scope in reversed(scopes):
            if node.id in scope:
                return scope[node.id]
        raise ValueError("unknown Icon variable " + node.id)
    if isinstance(node, ast.Subscript):
        return f"{val(node.value)}[({val(node.slice)}) + 1]"
    if isinstance(node, ast.BinOp):
        a, b = val(node.left), val(node.right)
        if isinstance(node.op, ast.Mod):
            return f"((({a} % {b}) + {b}) % {b})"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*"}.get(type(node.op))
        if op:
            return f"({a} {op} {b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({val(node.args[0])} / {val(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"~=", ast.Lt:"<", ast.LtE:"<=",
              ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({val(node.left)} {op} {val(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " & " if isinstance(node.op, ast.And) else " | "
        return "(" + op.join(val(v) for v in node.values) + ")"
    raise ValueError("unsupported Icon expression " + ast.dump(node))

def render_icon():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("DSL event identifiers differ from the event registry")
    lines = []
    for item in algorithms:
        scopes, blocks, locals_, body = [{}], [], [], []
        serial, indent = 0, 1
        def expr(s):
            return icon_expression(parse_dsl_expression(s), scopes)
        def declare(name):
            nonlocal serial
            serial += 1
            key = f"v{serial}"
            scopes[-1][name] = key
            locals_.append(key)
            return key
        def emit(s):
            body.append("  " * indent + s)
        for raw in item["body"].splitlines():
            line = raw.strip()
            if not line:
                continue
            if line == "end":
                kind, key = blocks.pop()
                if kind == "for":
                    emit(f"{key} +:= 1")
                scopes.pop()
                indent -= 1
                emit("}")
                continue
            if line == "else":
                scopes.pop()
                scopes.append({})
                body.append("  " * (indent - 1) + "} else {")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                size = expr(size)
                emit(f"{declare(name)} := list({size}, 0)")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                start = expr(start)
                scopes.append({})
                key = declare(name)
                emit(f"{key} := {start}")
                emit(f"while {key} < {expr(stop)} do {{")
                blocks.append(("for", key))
                indent += 1
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, condition = m.groups()
                emit(f"{kind} {expr(condition)} then {{" if kind == "if" else
                     f"while {expr(condition)} do {{")
                scopes.append({})
                blocks.append((kind, None))
                indent += 1
                continue
            if line.startswith("return "):
                emit(f"return {expr(line[7:])}")
            elif line.startswith("let "):
                name, val = line[4:].split("=", 1)
                val = expr(val.strip())
                emit(f"{declare(name.strip())} := {val}")
            else:
                left, right = line.split("=", 1)
                emit(f"{expr(left.strip())} := {expr(right.strip())}")
        if blocks:
            raise ValueError("unclosed Icon block")
        lines.append(f"procedure e_{item['id']}(n)")
        if locals_:
            lines.append("  local " + ", ".join(locals_))
        lines.extend(body + ["end", ""])
    lines.extend(["procedure main(args)", "  local n", "  n := integer(args[2])", "  case args[1] of {"])
    lines.extend(f'    "{x["id"]}": write(e_{x["id"]}(n))' for x in algorithms)
    lines.extend(['    default: stop("unknown event")', "  }", "end", ""])
    return "\n".join(lines)




def sml_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "(!v_" + node.id + ")"
    if isinstance(node, ast.Subscript):
        return f"Array.sub (!v_{node.value.id}, {sml_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"mod"}.get(type(node.op))
        if op:
            return f"({sml_value(node.left)} {op} {sml_value(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"({sml_value(node.args[0])} div {sml_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"<>", ast.Lt:"<", ast.LtE:"<=", ast.Gt:">", ast.GtE:">="}.get(type(node.ops[0]))
        if op:
            return f"({sml_value(node.left)} {op} {sml_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " andalso " if isinstance(node.op, ast.And) else " orelse "
        return "(" + op.join(sml_value(v) for v in node.values) + ")"
    raise ValueError("unsupported SML expression: " + ast.dump(node))


def render_sml():
    algorithms = json.loads(DSL_PATH.read_text())
    spec = json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("SML event identifiers differ")
    expr = lambda s: sml_value(parse_dsl_expression(s))
    lines = []
    for item in algorithms:
        body = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in body:
            m = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if m:
                (arrays if m.group(1) in ("array", "byte") else variables).add(m.group(2))
        if arrays & variables or "n" in arrays | variables:
            raise ValueError("SML name collision: " + item["id"])
        lines.append(f"fun e_{item['id']} n = let")
        for name in sorted(variables):
            lines.append(f"  val v_{name} = ref 0")
        for name in sorted(arrays):
            lines.append(f"  val v_{name} = ref (Array.array (0, 0))")
        lines.append("in (")
        indent, blocks, serial = 1, [], 0
        for line in body:
            pad = "  " * indent
            if line == "end":
                kind, extra = blocks.pop()
                indent -= 1
                if kind == "for":
                    lines.append("  " * (indent + 1) + f"v_{extra} := !v_{extra} + 1;")
                lines.append("  " * indent + ("()) ; ()) end;" if kind == "for" else "()) else ();" if kind == "if" else "());"))
                continue
            if line == "else":
                blocks[-1] = ("ifelse", None)
                lines.append("  " * (indent - 1) + "()) else (")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                lines.append(pad + f"v_{name} := Array.array ({expr(size)}, 0);")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, stop = m.groups()
                serial += 1
                lines.append(pad + f"let val stop_{serial} = {expr(stop)} in (v_{name} := {expr(start)};")
                lines.append(pad + f"while !v_{name} < stop_{serial} do (")
                blocks.append(("for", name))
                indent += 1
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, cond = m.groups()
                lines.append(pad + (f"if {expr(cond)} then (" if kind == "if" else f"while {expr(cond)} do ("))
                blocks.append((kind, None))
                indent += 1
                continue
            if line.startswith("return "):
                lines.append(pad + expr(line[7:]))
                continue
            if line.startswith("let "):
                line = line[4:]
            left, right = line.split("=", 1)
            left, right = left.strip(), right.strip()
            sub = re.fullmatch(r"(\w+)\[(.+)\]", left)
            if sub:
                name, idx = sub.groups()
                lines.append(pad + f"Array.update (!v_{name}, {expr(idx)}, {expr(right)});")
            else:
                lines.append(pad + f"v_{left} := {expr(right)};")
        if blocks:
            raise ValueError("unclosed SML block")
        lines.extend([") end;", ""])
    lines.extend(["val args = rev (CommandLine.arguments ());",
                  "val event = List.nth (args, 1);",
                  "val n = valOf (Int.fromString (List.nth (args, 0)));",
                  "val result = case event of"])
    lines.extend(f'  "{x["id"]}" => e_{x["id"]} n |' for x in algorithms)
    lines.extend(['  _ => raise Fail "unknown event";', 'print (Int.toString result ^ "\\n");', ""])
    return "\n".join(lines)

def basic_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"v_{node.value.id}({basic_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        a,b=basic_value(node.left),basic_value(node.right)
        if isinstance(node.op, ast.Mod):
            return f"mod({a},{b})"
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*"}.get(type(node.op))
        if op: return f"({a}{op}{b})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id=="div":
        return f"int({basic_value(node.args[0])}/{basic_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"=",ast.NotEq:"<>",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op: return f"({basic_value(node.left)}{op}{basic_value(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op=" and " if isinstance(node.op,ast.And) else " or "
        return "("+op.join(basic_value(v) for v in node.values)+")"
    raise ValueError("unsupported BASIC expression: "+ast.dump(node))



def render_basic():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms} != set(spec["events"]):
        raise ValueError("BASIC event identifiers differ")
    expr=lambda s: basic_value(parse_dsl_expression(s))
    lines=[]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m: (arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays & variables or "n" in arrays|variables:
            raise ValueError("BASIC name collision: "+item["id"])
        lines.append(f"sub e_{item['id']}(n)")
        for v in sorted(variables): lines.append(f"  local v_{v}")
        indent,blocks,serial=1,[],0
        local_pos=len(lines)
        temps=[]
        def condition(text, depth):
            def emit_node(node, level):
                nonlocal serial
                serial+=1
                name=f"cond_{serial}"
                temps.append(name)
                pad="  "*level
                if isinstance(node, ast.BoolOp):
                    is_and=isinstance(node.op,ast.And)
                    lines.append(pad+f"{name}={1 if is_and else 0}")
                    for child in node.values:
                        test=f"{name}<>0" if is_and else f"{name}=0"
                        lines.append(pad+f"if {test} then")
                        value=emit_node(child,level+1)
                        lines.append("  "*(level+1)+f"{name}={value}")
                        lines.append(pad+"endif")
                else:
                    lines.append(pad+f"{name}={basic_value(node)}")
                return name
            return emit_node(parse_dsl_expression(text),depth)
        for line in body:
            pad="  "*indent
            if line=="end":
                kind,name=blocks.pop()
                indent-=1
                if kind=="for":
                    lines.append("  "*(indent+1)+f"v_{name}=v_{name}+1")
                    lines.append("  "*indent+"wend")
                elif kind=="while":
                    value=condition(name,indent+1)
                    lines.append("  "*(indent+1)+f"loop_{indent}={value}")
                    lines.append("  "*indent+"wend")
                else: lines.append("  "*indent+"endif")
                continue
            if line=="else":
                lines.append("  "*(indent-1)+"else");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"dim v_{name}({expr(size)})");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"v_{name}={expr(start)}")
                lines.append(pad+f"while v_{name}<{expr(stop)}")
                blocks.append(("for",name));indent+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,cond=m.groups()
                value=condition(cond,indent)
                if kind=="if":
                    lines.append(pad+f"if {value} then")
                    blocks.append((kind,None))
                else:
                    loop=f"loop_{indent}"
                    temps.append(loop)
                    lines.append(pad+f"{loop}={value}")
                    lines.append(pad+f"while {loop}")
                    blocks.append((kind,cond))
                indent+=1;continue
            if line.startswith("return "):
                lines.append(pad+"return "+expr(line[7:]));continue
            if line.startswith("let "): line=line[4:]
            a,b=line.split("=",1)
            lines.append(pad+expr(a.strip())+"="+expr(b.strip()))
        if blocks: raise ValueError("unclosed BASIC block")
        lines[local_pos:local_pos]=["  local "+v for v in sorted(set(temps))]
        lines.extend(["end sub",""])
    lines.extend(['event$=peek$("argument")','n=val(peek$("argument"))'])
    for item in algorithms:
        lines.extend([f'if event$="{item["id"]}" then',f"  print e_{item['id']}(n)","  end","endif"])
    lines.extend(["end",""])
    return "\n".join(lines)


def render_mit_scheme():
    return render_scheme().replace("(cdr (command-line))", "(command-line-arguments)")



def render_objc():
    # Each event is an Objective-C class method. The C integer and array
    # operations remain explicit so the algorithm matches the other targets.
    source=(ROOT/"src/championship.c").read_text()
    head,main=source.split("int main(",1)
    names=re.findall(r"static int e_(\w+)\(int n\)\{",head)
    spec=json.loads(SPEC_PATH.read_text())
    if set(names)!=set(spec["events"]):
        raise ValueError("Objective-C event identifiers differ")
    first=head.index("static int e_")
    prefix,methods=head[:first],head[first:]
    methods=re.sub(r"static int e_(\w+)\(int n\)\{",r"+ (int)e_\1:(int)n {",methods)
    declarations="\n".join(f"+ (int)e_{name}:(int)n;" for name in names)
    main=re.sub(r"e_(\w+)\(n\)",r"[Championship e_\1:n]",main)
    return (prefix+"__attribute__((objc_root_class))\n@interface Championship\n"+
            declarations+"\n@end\n@implementation Championship\n"+methods+
            "\n@end\nint main("+main)




def vb_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value,int):
        return str(node.value)+"L"
    if isinstance(node, ast.Name):
        return "n" if node.id=="n" else "v_"+node.id
    if isinstance(node, ast.Subscript):
        return f"v_{node.value.id}({vb_value(node.slice)})"
    if isinstance(node, ast.BinOp):
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Mod:"Mod"}.get(type(node.op))
        if op: return f"({vb_value(node.left)} {op} {vb_value(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"({vb_value(node.args[0])} \\ {vb_value(node.args[1])})"
    if isinstance(node, ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"=",ast.NotEq:"<>",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op: return f"({vb_value(node.left)} {op} {vb_value(node.comparators[0])})"
    if isinstance(node,ast.BoolOp):
        op=" AndAlso " if isinstance(node.op,ast.And) else " OrElse "
        return "("+op.join(vb_value(v) for v in node.values)+")"
    raise ValueError("unsupported Visual Basic expression: "+ast.dump(node))


def render_vb():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):
        raise ValueError("Visual Basic event identifiers differ")
    expr=lambda s: vb_value(parse_dsl_expression(s))
    lines=["Imports System","Module Championship"]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m: (arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays & variables or "n" in arrays|variables:
            raise ValueError("Visual Basic name collision: "+item["id"])
        lines.append(f"  Function e_{item['id']}(n As Long) As Long")
        for v in sorted(variables): lines.append(f"    Dim v_{v} As Long")
        for v in sorted(arrays): lines.append(f"    Dim v_{v}() As Long = Nothing")
        indent,blocks=2,[]
        for line in body:
            pad="  "*indent
            if line=="end":
                kind,name=blocks.pop()
                indent-=1
                if kind=="for":
                    lines.append("  "*(indent+1)+f"v_{name} += 1")
                lines.append("  "*indent+("End If" if kind=="if" else "End While"))
                continue
            if line=="else":
                lines.append("  "*(indent-1)+"Else");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"ReDim v_{name}(CInt({expr(size)}) - 1)");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"v_{name} = {expr(start)}")
                lines.append(pad+f"While v_{name} < {expr(stop)}")
                blocks.append(("for",name));indent+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,cond=m.groups()
                lines.append(pad+(f"If {expr(cond)} Then" if kind=="if" else f"While {expr(cond)}"))
                blocks.append((kind,None));indent+=1;continue
            if line.startswith("return "):
                lines.append(pad+"Return "+expr(line[7:]));continue
            if line.startswith("let "): line=line[4:]
            a,b=line.split("=",1)
            lines.append(pad+expr(a.strip())+" = "+expr(b.strip()))
        if blocks: raise ValueError("unclosed Visual Basic block")
        lines.extend(["  End Function",""])
    lines.extend(["  Sub Main(args As String())","    Dim n As Long = Long.Parse(args(1))","    Dim answer As Long",
                  "    Select Case args(0)"])
    lines.extend(f'      Case "{x["id"]}" : answer = e_{x["id"]}(n)' for x in algorithms)
    lines.extend(["      Case Else : Environment.Exit(2)","    End Select","    Console.WriteLine(answer)",
                  "  End Sub","End Module",""])
    return "\n".join(lines)


def postscript_value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"v_{node.value.id} {postscript_value(node.slice)} get"
    if isinstance(node, ast.BinOp):
        op={ast.Add:"add",ast.Sub:"sub",ast.Mult:"mul",ast.Mod:"mod"}.get(type(node.op))
        if op: return f"{postscript_value(node.left)} {postscript_value(node.right)} {op}"
    if isinstance(node, ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"{postscript_value(node.args[0])} {postscript_value(node.args[1])} idiv"
    if isinstance(node,ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"eq",ast.NotEq:"ne",ast.Lt:"lt",ast.LtE:"le",ast.Gt:"gt",ast.GtE:"ge"}.get(type(node.ops[0]))
        if op:return f"{postscript_value(node.left)} {postscript_value(node.comparators[0])} {op}"
    if isinstance(node,ast.BoolOp):
        values=[postscript_value(v) for v in node.values]
        for right in values[1:]:
            left=values[0]
            if isinstance(node.op,ast.And):
                values[0]=f"{left} {{ {right} }} {{ false }} ifelse"
            else:
                values[0]=f"{left} {{ true }} {{ {right} }} ifelse"
            values.pop(1)
        return values[0]
    raise ValueError("unsupported PostScript expression: "+ast.dump(node))


def render_postscript():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):
        raise ValueError("PostScript event identifiers differ")
    expr=lambda s:postscript_value(parse_dsl_expression(s))
    lines=["%!PS-Adobe-3.0","/events 60 dict def"]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m:(arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays&variables or "n" in arrays|variables:
            raise ValueError("PostScript name collision: "+item["id"])
        lines.append(f"/e_{item['id']} {{")
        lines.append("  /n exch def")
        for v in sorted(variables):lines.append(f"  /v_{v} 0 def")
        for v in sorted(arrays):lines.append(f"  /v_{v} [] def")
        indent,blocks=1,[]
        for line in body:
            pad="  "*indent
            if line=="end":
                kind=blocks.pop()
                indent-=1
                if kind=="for":lines.append("  "*indent+"} for")
                elif kind=="while":lines.append("  "*indent+"} { exit } ifelse } loop")
                elif kind=="ifelse":lines.append("  "*indent+"} ifelse")
                else:lines.append("  "*indent+"} if")
                continue
            if line=="else":
                blocks[-1]="ifelse"
                lines.append("  "*(indent-1)+"} {");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"{expr(size)} array /v_{name} exch def")
                lines.append(pad+f"0 1 v_{name} length 1 sub {{ v_{name} exch 0 put }} for");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"{expr(start)} 1 {expr(stop)} 1 sub {{ /v_{name} exch def")
                blocks.append("for");indent+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,cond=m.groups()
                if kind=="if":lines.append(pad+f"{expr(cond)} {{")
                else:lines.append(pad+f"{{ {expr(cond)} {{")
                blocks.append(kind);indent+=1;continue
            if line.startswith("return "):
                lines.append(pad+expr(line[7:]));continue
            if line.startswith("let "):line=line[4:]
            left,right=line.split("=",1)
            left,right=left.strip(),right.strip()
            sub=re.fullmatch(r"(\w+)\[(.+)\]",left)
            if sub:
                name,index=sub.groups()
                lines.append(pad+f"v_{name} {expr(index)} {expr(right)} put")
            else:lines.append(pad+f"{expr(right)} /v_{left} exch def")
        if blocks:raise ValueError("unclosed PostScript block")
        lines.extend(["} def",""])
    lines.extend(["/main { /n exch def /event exch def events event cvn get n exch exec = } def","events begin"])
    lines.extend(f"/{x['id']} /e_{x['id']} load def" for x in algorithms)
    lines.extend(["end",""])
    return "\n".join(lines)


def render_emacs_lisp():
    source=render_lisp()
    body=source.split("(let* ((args #+sbcl",1)[0]
    body=body.replace("(defun ","(cl-defun ").replace("(loop ","(cl-loop ")
    body=body.replace("(return-from ","(cl-return-from ").replace("(make-array ","(championship-make-array ")
    return (';;; -*- lexical-binding: t; -*-\n(require \'cl-lib)\n(defun championship-make-array (size &rest options) (make-vector size (plist-get options :initial-element)))\n'+body+
            '(let* ((args (last command-line-args 2))\n'
            '       (name (intern (concat "e_" (car args))))\n'
            '       (n (string-to-number (cadr args))))\n'
            '  (princ (funcall name n)) (princ "\\n"))\n(kill-emacs 0)\n')



def coffee_value(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,int):return str(node.value)
    if isinstance(node,ast.Name):return "n" if node.id=="n" else "v_"+node.id
    if isinstance(node,ast.Subscript):return f"v_{node.value.id}[{coffee_value(node.slice)}]"
    if isinstance(node,ast.BinOp):
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Mod:"%"}.get(type(node.op))
        if op:return f"({coffee_value(node.left)} {op} {coffee_value(node.right)})"
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"Math.floor({coffee_value(node.args[0])} / {coffee_value(node.args[1])})"
    if isinstance(node,ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"is",ast.NotEq:"isnt",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op:return f"({coffee_value(node.left)} {op} {coffee_value(node.comparators[0])})"
    if isinstance(node,ast.BoolOp):
        op=" and " if isinstance(node.op,ast.And) else " or "
        return "("+op.join(coffee_value(x) for x in node.values)+")"
    raise ValueError("unsupported CoffeeScript expression: "+ast.dump(node))


def render_coffee():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):
        raise ValueError("CoffeeScript event identifiers differ")
    expr=lambda s:coffee_value(parse_dsl_expression(s))
    lines=[]
    for item in algorithms:
        lines.append(f"e_{item['id']} = (n) ->")
        depth,blocks=1,[]
        for raw in item["body"].splitlines():
            line=raw.strip()
            if not line:continue
            pad="  "*depth
            if line=="end":
                kind,name=blocks.pop()
                if kind=="for":lines.append(pad+f"v_{name} += 1")
                depth-=1;continue
            if line=="else":
                lines.append("  "*(depth-1)+"else");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"v_{name} = new Array({expr(size)}).fill(0)");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"v_{name} = {expr(start)}")
                lines.append(pad+f"while v_{name} < {expr(stop)}")
                blocks.append(("for",name));depth+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,test=m.groups()
                lines.append(pad+f"{kind} {expr(test)}")
                blocks.append((kind,None));depth+=1;continue
            if line.startswith("return "):
                lines.append(pad+"return "+expr(line[7:]));continue
            if line.startswith("let "):line=line[4:]
            a,b=line.split("=",1)
            lines.append(pad+expr(a.strip())+" = "+expr(b.strip()))
        if blocks:raise ValueError("unclosed CoffeeScript block")
        lines.append("")
    lines.append("events =")
    lines.extend(f"  {x['id']}: e_{x['id']}" for x in algorithms)
    lines.extend(["result = events[process.argv[2]](Number(process.argv[3]))","console.log result",""])
    return "\n".join(lines)



def render_typescript():
    source=(ROOT/"src/championship.js").read_text()
    source=re.sub(r"function (e_\w+)\(n\)",r"function \1(n: number): number",source)
    source=source.replace("function divi(a,b)","function divi(a: number, b: number): number")
    source=source.replace("const events = {","const events: Record<string, (n: number) => number> = {")
    return "declare const process: { argv: string[] };\n"+source


def render_chicken():
    return "(import scheme (chicken base) (chicken process-context))\n" + render_scheme().replace("(cdr (command-line))", "(command-line-arguments)")



def bash_value(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,int):return str(node.value)
    if isinstance(node,ast.Name):return "n" if node.id=="n" else "v_"+node.id
    if isinstance(node,ast.Subscript):return f"v_{node.value.id}[{bash_value(node.slice)}]"
    if isinstance(node,ast.BinOp):
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Mod:"%"}.get(type(node.op))
        if op:return f"({bash_value(node.left)} {op} {bash_value(node.right)})"
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"({bash_value(node.args[0])} / {bash_value(node.args[1])})"
    if isinstance(node,ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"==",ast.NotEq:"!=",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op:return f"({bash_value(node.left)} {op} {bash_value(node.comparators[0])})"
    if isinstance(node,ast.BoolOp):
        op=" && " if isinstance(node.op,ast.And) else " || "
        return "("+op.join(bash_value(x) for x in node.values)+")"
    raise ValueError("unsupported Bash expression: "+ast.dump(node))



def render_bash():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):
        raise ValueError("Bash event identifiers differ")
    expr=lambda s:bash_value(parse_dsl_expression(s))
    lines=["#!/usr/bin/env bash","set -f",""]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m:(arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays&variables or "n" in arrays|variables:raise ValueError("Bash name collision")
        lines.append(f"e_{item['id']}() {{")
        lines.append('  local n="$1" __index')
        for name in sorted(variables):lines.append(f"  local v_{name}=0")
        for name in sorted(arrays):lines.append(f"  local -a v_{name}=()")
        depth,blocks=1,[]
        for line in body:
            pad="  "*depth
            if line=="end":
                kind=blocks.pop();depth-=1
                lines.append("  "*depth+("fi" if kind=="if" else "done"));continue
            if line=="else":
                lines.append("  "*(depth-1)+"else");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"v_{name}=()")
                lines.append(pad+f"for ((__index=0; __index<{expr(size)}; ++__index)); do v_{name}[__index]=0; done")
                continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"for ((v_{name}={expr(start)}; v_{name}<{expr(stop)}; ++v_{name})); do")
                blocks.append("for");depth+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,test=m.groups()
                lines.append(pad+f"{kind} (( {expr(test)} )); "+("then" if kind=="if" else "do"))
                blocks.append(kind);depth+=1;continue
            if line.startswith("return "):
                lines.append(pad+f"result=$(({expr(line[7:])}))")
                lines.append(pad+"return 0");continue
            if line.startswith("let "):line=line[4:]
            a,b=line.split("=",1)
            lines.append(pad+f"(( {expr(a.strip())} = {expr(b.strip())} ))")
        if blocks:raise ValueError("unclosed Bash block")
        lines.extend(["}",""])
    lines.extend(['[[ $# == 2 && $2 =~ ^[0-9]+$ ]] || exit 2','n=$((10#$2))','result=0','case "$1" in'])
    lines.extend(f"  {x['id']}) e_{x['id']} \"$n\" ;;" for x in algorithms)
    lines.extend(["  *) exit 2 ;;","esac","printf '%s\\n' \"$result\"",""])
    return "\n".join(lines)




def v_value(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,int):return str(node.value)
    if isinstance(node,ast.Name):return "n" if node.id=="n" else "v_"+node.id
    if isinstance(node,ast.Subscript):return f"v_{node.value.id}[{v_value(node.slice)}]"
    if isinstance(node,ast.BinOp):
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Mod:"%"}.get(type(node.op))
        if op:return f"({v_value(node.left)} {op} {v_value(node.right)})"
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"({v_value(node.args[0])} / {v_value(node.args[1])})"
    if isinstance(node,ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"==",ast.NotEq:"!=",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op:return f"({v_value(node.left)} {op} {v_value(node.comparators[0])})"
    if isinstance(node,ast.BoolOp):
        op=" && " if isinstance(node.op,ast.And) else " || "
        return "("+op.join(v_value(x) for x in node.values)+")"
    raise ValueError("unsupported V expression: "+ast.dump(node))



def render_v():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):raise ValueError("V event identifiers differ")
    expr=lambda s:v_value(parse_dsl_expression(s))
    lines=["module main","","import os",""]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m:(arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays&variables or "n" in arrays|variables:raise ValueError("V name collision")
        lines.append(f"fn e_{item['id']}(n int) int {{")
        lines.append("  _ = n")
        for name in sorted(variables):lines.append(f"  mut v_{name} := 0")
        for name in sorted(arrays):lines.append(f"  mut v_{name} := []int{{}}")
        depth,blocks=1,[]
        for line in body:
            pad="  "*depth
            if line=="end":
                kind,name=blocks.pop()
                if kind=="for":lines.append(pad+f"v_{name}++")
                depth-=1;lines.append("  "*depth+"}");continue
            if line=="else":
                lines.append("  "*(depth-1)+"} else {");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"v_{name} = []int{{len: {expr(size)}}}");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"v_{name} = {expr(start)}")
                lines.append(pad+f"for v_{name} < {expr(stop)} {{")
                blocks.append(("for",name));depth+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,test=m.groups()
                condition=expr(test)
                if condition.startswith("(") and condition.endswith(")"):condition=condition[1:-1]
                lines.append(pad+("if " if kind=="if" else "for ")+condition+" {")
                blocks.append((kind,None));depth+=1;continue
            if line.startswith("return "):
                lines.append(pad+"return "+expr(line[7:]));continue
            if line.startswith("let "):line=line[4:]
            a,b=line.split("=",1)
            lines.append(pad+expr(a.strip())+" = "+expr(b.strip()))
        if blocks:raise ValueError("unclosed V block")
        lines.extend(["}",""])
    lines.extend(["fn main() {","  if os.args.len != 3 { exit(2) }","  n := os.args[2].int()",
                  "  mut result := 0","  match os.args[1] {"])
    lines.extend(f"    '{x['id']}' {{ result = e_{x['id']}(n) }}" for x in algorithms)
    lines.extend(["    else { exit(2) }","  }","  println(result)","}",""])
    return "\n".join(lines)



def render_livescript():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):raise ValueError("LiveScript event identifiers differ")
    expr=lambda s:coffee_value(parse_dsl_expression(s))
    lines=[]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m:(arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays&variables or "n" in arrays|variables:raise ValueError("LiveScript name collision")
        lines.append(f"e_{item['id']} = (n) ->")
        for name in sorted(variables):lines.append(f"  v_{name} = 0")
        for name in sorted(arrays):lines.append(f"  v_{name} = []")
        depth,blocks=1,[]
        for line in body:
            pad="  "*depth
            if line=="end":
                kind,name=blocks.pop()
                if kind=="for":lines.append(pad+f"v_{name} := v_{name} + 1")
                depth-=1;continue
            if line=="else":
                lines.append("  "*(depth-1)+"else");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"v_{name} := Array({expr(size)}).fill(0)");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"v_{name} := {expr(start)}")
                lines.append(pad+f"while v_{name} < {expr(stop)}")
                blocks.append(("for",name));depth+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,test=m.groups()
                lines.append(pad+f"{kind} {expr(test)}")
                blocks.append((kind,None));depth+=1;continue
            if line.startswith("return "):
                lines.append(pad+"return "+expr(line[7:]));continue
            if line.startswith("let "):line=line[4:]
            a,b=line.split("=",1)
            op=" = " if "[" in a else " := "
            lines.append(pad+expr(a.strip())+op+expr(b.strip()))
        if blocks:raise ValueError("unclosed LiveScript block")
        lines.append("")
    lines.append("events = {"+", ".join(f"{x['id']}: e_{x['id']}" for x in algorithms)+"}")
    lines.extend(["result = events[process.argv[2]](Number(process.argv[3]))","console.log result",""])
    return "\n".join(lines)



def fennel_value(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,int):return str(node.value)
    if isinstance(node,ast.Name):return "n" if node.id=="n" else "v_"+node.id
    if isinstance(node,ast.Subscript):return f"(. v_{node.value.id} {fennel_value(node.slice)})"
    if isinstance(node,ast.BinOp):
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Mod:"%"}.get(type(node.op))
        if op:return f"({op} {fennel_value(node.left)} {fennel_value(node.right)})"
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"(math.floor (/ {fennel_value(node.args[0])} {fennel_value(node.args[1])}))"
    if isinstance(node,ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"=",ast.NotEq:"~=",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op:return f"({op} {fennel_value(node.left)} {fennel_value(node.comparators[0])})"
    if isinstance(node,ast.BoolOp):
        op="and" if isinstance(node.op,ast.And) else "or"
        return "("+op+" "+" ".join(fennel_value(x) for x in node.values)+")"
    raise ValueError("unsupported Fennel expression: "+ast.dump(node))



def render_fennel():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):raise ValueError("Fennel event identifiers differ")
    expr=lambda s:fennel_value(parse_dsl_expression(s))
    lines=[]
    for item in algorithms:
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m:(arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays&variables or "n" in arrays|variables:raise ValueError("Fennel name collision")
        lines.append(f"(fn e_{item['id']} [n]")
        lines.append("  (let [(ok result) (pcall (fn []")
        for name in sorted(variables):lines.append(f"    (var v_{name} 0)")
        for name in sorted(arrays):lines.append(f"    (var v_{name} {{}})")
        depth,blocks=2,[]
        for line in body:
            pad="  "*depth
            if line=="end":
                kind,name=blocks.pop()
                if kind=="for":lines.append(pad+f"(set v_{name} (+ v_{name} 1))")
                depth-=1;lines.append("  "*depth+"))");continue
            if line=="else":
                lines.append("  "*(depth-1)+") (do");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                lines.append(pad+f"(set v_{name} {{}})")
                lines.append(pad+f"(for [idx 0 (- {expr(size)} 1)] (tset v_{name} idx 0))");continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                lines.append(pad+f"(set v_{name} {expr(start)})")
                lines.append(pad+f"(while (< v_{name} {expr(stop)}) (do")
                blocks.append(("for",name));depth+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,test=m.groups()
                lines.append(pad+(f"(if {expr(test)} (do" if kind=="if" else f"(while {expr(test)} (do"))
                blocks.append((kind,None));depth+=1;continue
            if line.startswith("return "):
                lines.append(pad+f"(error [{expr(line[7:])}] 0)");continue
            if line.startswith("let "):line=line[4:]
            a,b=line.split("=",1)
            sub=re.fullmatch(r"(\w+)\[(.+)\]",a.strip())
            if sub:
                name,index=sub.groups()
                lines.append(pad+f"(tset v_{name} {expr(index)} {expr(b.strip())})")
            else:lines.append(pad+f"(set {expr(a.strip())} {expr(b.strip())})")
        if blocks:raise ValueError("unclosed Fennel block")
        # Close the two forms opened for each conditional and loop.
        lines.extend(["    nil))]","    (if ok result (if (= (type result) \"table\") (. result 1) (error result)))))",""])
    lines.append("(local events {"+" ".join(f":{x['id']} e_{x['id']}" for x in algorithms)+"})")
    lines.extend(["(print ((. events (. arg 1)) (tonumber (. arg 2))))",""])
    return "\n".join(lines)



def modula_name(name):
    return "V"+name.replace("_","X")



def modula_value(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,int):return str(node.value)
    if isinstance(node,ast.Name):return "n" if node.id=="n" else modula_name(node.id)
    if isinstance(node,ast.Subscript):return f"{modula_name(node.value.id)}^[{modula_value(node.slice)}]"
    if isinstance(node,ast.BinOp):
        op={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Mod:" MOD "}.get(type(node.op))
        if op:return f"({modula_value(node.left)}{op}{modula_value(node.right)})"
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="div":
        return f"({modula_value(node.args[0])} DIV {modula_value(node.args[1])})"
    if isinstance(node,ast.Compare) and len(node.ops)==1:
        op={ast.Eq:"=",ast.NotEq:"#",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}.get(type(node.ops[0]))
        if op:return f"({modula_value(node.left)} {op} {modula_value(node.comparators[0])})"
    raise ValueError("unsupported Modula-2 expression: "+ast.dump(node))



def render_modula():
    algorithms=json.loads(DSL_PATH.read_text())
    spec=json.loads(SPEC_PATH.read_text())
    if {x["id"] for x in algorithms}!=set(spec["events"]):
        raise ValueError("Modula-2 event identifiers differ")
    expr=lambda s:modula_value(parse_dsl_expression(s))
    lines=["MODULE Championship;",
           "FROM SYSTEM IMPORT ADDRESS, TSIZE;",
           "FROM Storage IMPORT ALLOCATE;",
           "FROM Args IMPORT GetArg;",
           "FROM InOut IMPORT WriteInt, WriteLn;",
           "TYPE Vec = POINTER TO ARRAY [0..1000001] OF INTEGER;",
           "PROCEDURE Equal(a, b: ARRAY OF CHAR): BOOLEAN;",
           "VAR i: CARDINAL;",
           "BEGIN",
           "  i := 0;",
           "  WHILE i <= HIGH(a) DO",
           "    IF i > HIGH(b) THEN RETURN a[i] = 0C END;",
           "    IF a[i] # b[i] THEN RETURN FALSE END;",
           "    IF a[i] = 0C THEN RETURN TRUE END;",
           "    INC(i)",
           "  END;",
           "  RETURN i > HIGH(b)",
           "END Equal;",""]
    names=["E"+x["id"].replace("_","X") for x in algorithms]
    if len(set(names))!=len(names):raise ValueError("Modula-2 procedure collision")
    for item,proc in zip(algorithms,names):
        body=[l.strip() for l in item["body"].splitlines() if l.strip()]
        arrays,variables=set(),set()
        for line in body:
            m=re.match(r"(array|byte|let|for)\s+(\w+)",line)
            if m:(arrays if m.group(1) in ("array","byte") else variables).add(m.group(2))
        if arrays&variables or "n" in arrays|variables:raise ValueError("Modula-2 name collision")
        out=[]
        temps=[]
        def condition(node,depth):
            key=f"C{len(temps)}"
            temps.append(key)
            pad="  "*depth
            if isinstance(node,ast.BoolOp):
                both=isinstance(node.op,ast.And)
                out.append(pad+f"{key} := {'TRUE' if both else 'FALSE'};")
                for child in node.values:
                    out.append(pad+f"IF {' ' if both else 'NOT '}{key} THEN")
                    sub=condition(child,depth+1)
                    out.append("  "*(depth+1)+f"{key} := {sub}")
                    out.append(pad+"END;")
            else:out.append(pad+f"{key} := {modula_value(node)};")
            return key
        depth,blocks=1,[]
        for line in body:
            pad="  "*depth
            if line=="end":
                kind,extra=blocks.pop()
                if kind=="for":
                    out.append(pad+f"INC({modula_name(extra)});")
                if kind=="while":
                    test,key=extra
                    sub=condition(parse_dsl_expression(test),depth)
                    out.append(pad+f"{key} := {sub};")
                depth-=1
                out.append("  "*depth+"END;");continue
            if line=="else":
                out.append("  "*(depth-1)+"ELSE");continue
            m=re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)",line)
            if m:
                _,name,size=m.groups()
                out.append(pad+f"ALLOCATE(addr, VAL(CARDINAL, {expr(size)}) * TSIZE(INTEGER));")
                out.append(pad+"IF addr = NIL THEN HALT END;")
                out.append(pad+f"{modula_name(name)} := Vec(addr);")
                out.append(pad+f"idx := 0; WHILE idx < {expr(size)} DO {modula_name(name)}^[idx] := 0; INC(idx) END;")
                continue
            m=re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)",line)
            if m:
                name,start,stop=m.groups()
                out.append(pad+f"{modula_name(name)} := {expr(start)};")
                out.append(pad+f"WHILE {modula_name(name)} < {expr(stop)} DO")
                blocks.append(("for",name));depth+=1;continue
            m=re.fullmatch(r"(if|while)\s+(.+)",line)
            if m:
                kind,test=m.groups()
                key=condition(parse_dsl_expression(test),depth)
                if kind=="if":out.append(pad+f"IF {key} THEN")
                else:out.append(pad+f"WHILE {key} DO")
                blocks.append((kind,(test,key)));depth+=1;continue
            if line.startswith("return "):
                out.append(pad+"RETURN "+expr(line[7:])+";");continue
            if line.startswith("let "):line=line[4:]
            left,right=line.split("=",1)
            out.append(pad+expr(left.strip())+" := "+expr(right.strip())+";")
        # Insert loop increments before their matching END by tracking generated
        # source indentation, independently of condition temporaries.
        if blocks:raise ValueError("unclosed Modula-2 block")
        # The FOR implementation uses a WHILE with an explicit increment.
        # Rewrite its matching END while retaining nested IF/WHILE blocks.
        rewritten=[]
        for line in out:
            rewritten.append(line)
        lines.append(f"PROCEDURE {proc}(n: INTEGER): INTEGER;")
        lines.append("VAR idx: INTEGER; addr: ADDRESS;")
        if variables:lines.append("    "+", ".join(modula_name(v) for v in sorted(variables))+": INTEGER;")
        if arrays:lines.append("    "+", ".join(modula_name(v) for v in sorted(arrays))+": Vec;")
        if temps:lines.append("    "+", ".join(temps)+": BOOLEAN;")
        lines.append("BEGIN")
        lines.extend(rewritten)
        lines.extend([f"END {proc};",""])
    lines.extend(["VAR event, number: ARRAY [0..127] OF CHAR;",
                  "    i: CARDINAL; n, result: INTEGER; found: BOOLEAN;",
                  "BEGIN",
                  "  FOR i := 0 TO HIGH(event) DO event[i] := 0C; number[i] := 0C END;",
                  "  IF NOT GetArg(event, 1) THEN HALT END;",
                  "  IF NOT GetArg(number, 2) THEN HALT END;",
                  "  n := 0; i := 0;",
                  "  WHILE (i <= HIGH(number)) AND (number[i] # 0C) DO",
                  '    n := n * 10 + VAL(INTEGER, ORD(number[i])) - VAL(INTEGER, ORD("0")); INC(i)',
                  "  END;",
                  "  found := FALSE; result := 0;"])
    for item,proc in zip(algorithms,names):
        lines.append(f'  IF Equal(event, "{item["id"]}") THEN result := {proc}(n); found := TRUE END;')
    lines.extend(["  IF NOT found THEN HALT END;","  WriteInt(result, 0); WriteLn","END Championship.",""])
    return "\n".join(lines)



def render_js_runtime(runtime):
    source=(ROOT/"src/championship.js").read_text(encoding="utf-8")
    if runtime=="deno":
        return 'import process from "node:process";\n'+source
    if runtime=="quickjs":
        return 'const process = {argv: ["qjs", ...scriptArgs]};\n'+source
    raise ValueError(runtime)


def render_engine(runtime):
    source=(ROOT/"src/championship.js").read_text(encoding="utf-8").replace("console.log(","print(")
    args="arguments" if runtime=="jsc" else "scriptArgs"
    return 'const process = {argv: ["engine", "script", ...'+args+']};\n'+source


def render_mruby():
    source=(ROOT/"src/championship.rb").read_text(encoding="utf-8").replace("Array.new(", "Paged.make(")
    return """
class Paged
  def self.make(n, value)
    return Array.new(n, value) if n <= 32768
    Paged.new(value)
  end
  def initialize(value)
    @value = value
    @pages = {}
  end
  def [](i)
    page = @pages[i / 4096]
    page ? page[i % 4096] : @value
  end
  def []=(i, value)
    page = i / 4096
    @pages[page] ||= Array.new(4096, @value)
    @pages[page][i % 4096] = value
  end
end
"""+source


    parser.add_argument("--target", choices=("python", "jsc", "spidermonkey", "mruby", "livescript", "fennel", "modula", "deno", "quickjs", "bash", "v", "chicken", "typescript", "coffee", "emacs-lisp", "postscript", "vb", "basic", "mit-scheme", "objc", "sml", "rust", "nim", "d", "kotlin", "csharp", "fortran", "scala", "awk", "ocaml", "pascal", "tcl", "luajit", "r", "lisp", "scheme", "clojure", "swift", "dart", "julia", "zig", "groovy", "haxe", "haskell", "fsharp", "erlang", "elixir", "ada", "racket", "forth", "octave", "crystal", "raku", "powershell", "algol", "prolog", "rexx", "cobol", "icon"), default="python")
    default_output = ROOT / "build" / ({"python":"championship_generated.py","jsc":"championship_jsc.js","spidermonkey":"championship_spidermonkey.js","mruby":"championship_mruby.rb","livescript":"championship_livescript.ls","fennel":"championship_generated.fnl","modula":"Championship.mod","deno":"championship_deno.js","quickjs":"championship_quickjs.js","bash":"championship_bash.sh","v":"championship_generated.v","chicken":"championship_generated.chicken.scm","sml":"championship_generated.sml","vb":"championship_generated.vb","postscript":"championship_generated.ps","coffee":"championship_generated.coffee","typescript":"championship_typescript.ts","emacs-lisp":"championship_generated.el","basic":"championship_generated.yab","mit-scheme":"championship_generated.mit.scm","objc":"championship_generated_objc.m","rust":"championship_generated.rs","nim":"championship_generated.nim","d":"championship_generated.d","kotlin":"championship_generated.kt","csharp":"championship_generated.cs","fortran":"championship_generated.f90","scala":"championship_generated.scala","awk":"championship_generated.awk","ocaml":"championship_generated.ml","pascal":"championship_generated.pas","tcl":"championship_generated.tcl","luajit":"championship_generated.lua","r":"championship_generated.R","lisp":"championship_generated.lisp","scheme":"championship_generated.scm","clojure":"championship_generated.clj","swift":"championship_generated.swift","dart":"championship_generated.dart","julia":"championship_generated.jl","zig":"championship_generated.zig","groovy":"championship_generated.groovy","haxe":"Championship.hx","haskell":"Championship.hs","fsharp":"championship_generated.fs","erlang":"championship.erl","elixir":"championship_generated.ex","ada":"championship.adb","racket":"championship_generated.rkt","forth":"championship_generated.fsorth","octave":"championship_generated.m","crystal":"championship_generated.cr","raku":"championship_generated.raku","powershell":"championship_generated.ps1","algol":"championship_generated.a68","prolog":"championship_generated.pl","rexx":"championship_generated.rexx","cobol":"championship.cob","icon":"championship_generated.icn"}[args.target])
    output.write_text({"python":render,"jsc":lambda:render_engine("jsc"),"spidermonkey":lambda:render_engine("spidermonkey"),"mruby":render_mruby,"livescript":render_livescript,"fennel":render_fennel,"modula":render_modula,"deno":lambda:render_js_runtime("deno"),"quickjs":lambda:render_js_runtime("quickjs"),"bash":render_bash,"v":render_v,"chicken":render_chicken,"sml":render_sml,"vb":render_vb,"postscript":render_postscript,"coffee":render_coffee,"typescript":render_typescript,"emacs-lisp":render_emacs_lisp,"basic":render_basic,"mit-scheme":render_mit_scheme,"objc":render_objc,"rust":render_rust,"nim":render_nim,"d":render_d,"kotlin":lambda: render_managed("kotlin"),"csharp":render_csharp,"fortran":render_fortran,"scala":render_scala,"awk":render_awk,"ocaml":render_ocaml,"pascal":render_pascal,"tcl":render_tcl,"luajit":render_luajit,"r":render_r,"lisp":render_lisp,"scheme":render_scheme,"clojure":render_clojure,"swift":lambda: render_swift_dart("swift"),"dart":lambda: render_swift_dart("dart"),"julia":render_julia,"zig":render_zig,"groovy":render_groovy,"haxe":render_haxe,"haskell":render_haskell,"fsharp":render_fsharp,"erlang":lambda: render_beam("erlang"),"elixir":lambda: render_beam("elixir"),"ada":render_ada,"racket":render_racket,"forth":render_forth,"octave":render_octave,"crystal":render_crystal,"raku":lambda: render_extra("raku"),"powershell":lambda: render_extra("powershell"),"algol":render_algol,"prolog":render_prolog,"rexx":render_rexx,"cobol":render_cobol,"icon":render_icon}[args.target](), encoding="utf-8"def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=("jsc", "spidermonkey", "mruby", "pike", "ring", "python", "livescript", "fennel", "modula", "deno", "quickjs", "bash", "v", "chicken", "typescript", "coffee", "emacs-lisp", "postscript", "vb", "basic", "mit-scheme", "objc", "sml", "rust", "nim", "d", "kotlin", "csharp", "fortran", "scala", "awk", "ocaml", "pascal", "tcl", "luajit", "r", "lisp", "scheme", "clojure", "swift", "dart", "julia", "zig", "groovy", "haxe", "haskell", "fsharp", "erlang", "elixir", "ada", "racket", "forth", "octave", "crystal", "raku", "powershell", "algol", "prolog", "rexx", "cobol", "icon", "vala", "chapel", "wren", "odin", "janet", "gleam", "squirrel"), default="python")
    parser.add_argument("--all", action="store_true", help="generate every registered target")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.all and args.output:
        parser.error("--all cannot be combined with --output")
    targets = parser._option_string_actions["--target"].choices if args.all else (args.target,)
    for target in targets:
        generate(target, args.output)


def generate(target, requested_output=None):
    default_output = ROOT / "build" / ({"jsc":"championship_jsc.js","spidermonkey":"championship_spidermonkey.js","mruby":"championship_mruby.rb","pike":"championship_generated.pike","ring":"championship_generated.ring","squirrel":"championship_generated.nut","gleam":"championship_generated.gleam","odin":"championship_generated.odin","janet":"championship_generated.janet","chapel":"championship_generated.chpl","wren":"championship_generated.wren","vala":"championship_generated.vala","python":"championship_generated.py","livescript":"championship_livescript.ls","fennel":"championship_generated.fnl","modula":"Championship.mod","deno":"championship_deno.js","quickjs":"championship_quickjs.js","bash":"championship_bash.sh","v":"championship_generated.v","chicken":"championship_generated.chicken.scm","sml":"championship_generated.sml","vb":"championship_generated.vb","postscript":"championship_generated.ps","coffee":"championship_generated.coffee","typescript":"championship_typescript.ts","emacs-lisp":"championship_generated.el","basic":"championship_generated.yab","mit-scheme":"championship_generated.mit.scm","objc":"championship_generated_objc.m","rust":"championship_generated.rs","nim":"championship_generated.nim","d":"championship_generated.d","kotlin":"championship_generated.kt","csharp":"championship_generated.cs","fortran":"championship_generated.f90","scala":"championship_generated.scala","awk":"championship_generated.awk","ocaml":"championship_generated.ml","pascal":"championship_generated.pas","tcl":"championship_generated.tcl","luajit":"championship_generated.lua","r":"championship_generated.R","lisp":"championship_generated.lisp","scheme":"championship_generated.scm","clojure":"championship_generated.clj","swift":"championship_generated.swift","dart":"championship_generated.dart","julia":"championship_generated.jl","zig":"championship_generated.zig","groovy":"championship_generated.groovy","haxe":"Championship.hx","haskell":"Championship.hs","fsharp":"championship_generated.fs","erlang":"championship.erl","elixir":"championship_generated.ex","ada":"championship.adb","racket":"championship_generated.rkt","forth":"championship_generated.fsorth","octave":"championship_generated.m","crystal":"championship_generated.cr","raku":"championship_generated.raku","powershell":"championship_generated.ps1","algol":"championship_generated.a68","prolog":"championship_generated.pl","rexx":"championship_generated.rexx","cobol":"championship.cob","icon":"championship_generated.icn"}[target])
    output = requested_output or default_output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text({"jsc":lambda:render_engine("jsc"),"spidermonkey":lambda:render_engine("spidermonkey"),"mruby":render_mruby,"pike":lambda: __import__("next_codegen").pike(),"ring":lambda: __import__("next_codegen").ring(),"squirrel":lambda: __import__("squirrel_codegen").render(),"gleam":lambda: __import__("extra_codegen").gleam(),"odin":lambda: __import__("extra_codegen").c_family("odin"),"janet":lambda: __import__("extra_codegen").janet(),"chapel":lambda: __import__("extra_codegen").c_family("chapel"),"wren":lambda: __import__("extra_codegen").c_family("wren"),"vala":lambda: __import__("extra_codegen").c_family("vala"),"python":render,"livescript":render_livescript,"fennel":render_fennel,"modula":render_modula,"deno":lambda:render_js_runtime("deno"),"quickjs":lambda:render_js_runtime("quickjs"),"bash":render_bash,"v":render_v,"chicken":render_chicken,"sml":render_sml,"vb":render_vb,"postscript":render_postscript,"coffee":render_coffee,"typescript":render_typescript,"emacs-lisp":render_emacs_lisp,"basic":render_basic,"mit-scheme":render_mit_scheme,"objc":render_objc,"rust":render_rust,"nim":render_nim,"d":render_d,"kotlin":lambda: render_managed("kotlin"),"csharp":render_csharp,"fortran":render_fortran,"scala":render_scala,"awk":render_awk,"ocaml":render_ocaml,"pascal":render_pascal,"tcl":render_tcl,"luajit":render_luajit,"r":render_r,"lisp":render_lisp,"scheme":render_scheme,"clojure":render_clojure,"swift":lambda: render_swift_dart("swift"),"dart":lambda: render_swift_dart("dart"),"julia":render_julia,"zig":render_zig,"groovy":render_groovy,"haxe":render_haxe,"haskell":render_haskell,"fsharp":render_fsharp,"erlang":lambda: render_beam("erlang"),"elixir":lambda: render_beam("elixir"),"ada":render_ada,"racket":render_racket,"forth":render_forth,"octave":render_octave,"crystal":render_crystal,"raku":lambda: render_extra("raku"),"powershell":lambda: render_extra("powershell"),"algol":render_algol,"prolog":render_prolog,"rexx":render_rexx,"cobol":render_cobol,"icon":render_icon}[target](), encoding="utf-8")
    print(f"Generated {len(json.loads(DSL_PATH.read_text()))} events for {target}: {output}")
if __name__ == "__main__":
    main()
