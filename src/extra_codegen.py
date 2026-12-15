"""Experimental generators for additional language implementations."""
import ast
import json
import re
from pathlib import Path
import championship_codegen as cg


def c_family(target):
    original = cg.simple_div_expression
    if target == "wren":
        cg.simple_div_expression = lambda text, unused: original(
            text, lambda a, b: f"(({a}) / ({b})).floor")
    try:
        source = cg.render_csharp()
    finally:
        cg.simple_div_expression = original
    lines = source.splitlines()
    stop = next(i for i, line in enumerate(lines) if "static void Main(" in line)
    methods = lines[2:stop]
    events = json.loads(cg.SPEC_PATH.read_text())["events"]
    result = []
    if target == "vala":
        result = ["class Championship : Object {"]
        result += [line.replace("static int e_", "public static int e_") for line in methods]
        result += ["}", "int main(string[] args) {",
                   "    if (args.length != 3) return 2;",
                   "    int n = int.parse(args[2]);", "    int result;",
                   "    switch (args[1]) {"]
        result += [f'    case "{e}": result = Championship.e_{e}(n); break;' for e in events]
        result += ["    default: return 2;", "    }",
                   '    stdout.printf("%d\\n", result);', "    return 0;", "}", ""]
        return "\n".join(result)
    if target == "odin":
        result = ["package main", 'import "core:fmt"', 'import "core:os"',
                  'import "core:strconv"', ""]
    elif target == "chapel":
        result = ["use IO;", ""]
    elif target == "wren":
        result = ['import "os" for Process', "class Championship {"]
    else:
        raise ValueError(target)
    for raw in methods:
        line = raw.strip()
        if not line:
            result.append("")
            continue
        pad = raw[:len(raw)-len(raw.lstrip())]
        m = re.fullmatch(r"static int (e_\w+)\(int n\) \{", line)
        if m:
            name = m.group(1)
            if target == "odin":
                line = f"{name} :: proc(n: int) -> int {{"
            elif target == "chapel":
                line = f"proc {name}(n: int): int {{"
            else:
                line = f"static {name}(n) {{"
        else:
            m = re.fullmatch(r"int\[\] (\w+) = new int\[(.*)\];", line)
            if m:
                name, size = m.groups()
                if target == "odin":
                    line = f"{name} := make([]int, {size})\n{pad}defer delete({name})"
                elif target == "chapel":
                    line = f"var {name}: [0..<({size})] int;"
                else:
                    line = f"var {name} = List.filled({size}, 0)"
            else:
                m = re.fullmatch(r"for \(int (\w+) = (.*); \1 < (.*); \+\+\1\) \{", line)
                if m:
                    name, start, end = m.groups()
                    if target == "odin":
                        line = f"for {name} := {start}; {name} < {end}; {name} += 1 {{"
                    elif target == "chapel":
                        line = f"for {name} in ({start})..<({end}) {{"
                    else:
                        line = f"for ({name} in ({start})...({end})) {{"
                else:
                    m = re.fullmatch(r"int (\w+) = (.*);", line)
                    if m:
                        name, value = m.groups()
                        if target == "odin": line = f"{name} := {value}"
                        elif target == "chapel": line = f"var {name}: int = {value};"
                        else: line = f"var {name} = {value}"
        if target == "odin" and line.startswith("while ("):
            line = "for " + line[len("while "):]
        if target in ("odin", "wren"):
            line = line.removesuffix(";")
        result.append(pad + line)
    if target == "odin":
        result += ["main :: proc() {", "    if len(os.args) != 3 { return }",
                   "    n, ok := strconv.parse_int(os.args[2], 10)",
                   "    if !ok { return }", "    result: int", "    switch os.args[1] {"]
        result += [f'    case "{e}": result = e_{e}(n)' for e in events]
        result += ["    case: return", "    }", "    fmt.println(result)", "}", ""]
    elif target == "chapel":
        result += ["proc main(args: [] string) {", '    if args.size != 3 then halt("args");',
                   "    const n = args[2]:int;", "    var result: int;",
                   "    select args[1] {"]
        result += [f'    when "{e}" do result = e_{e}(n);' for e in events]
        result += ['    otherwise do halt("event");', "    }", "    writeln(result);", "}", ""]
    else:
        result += ["}", "var args = Process.arguments", "var n = Num.fromString(args[1])",
                   "var event = args[0]"]
        for i, e in enumerate(events):
            result.append("if" +
                          f' (event == "{e}") {{ System.print(Championship.e_{e}(n)) }}')
        result += [""]
    return "\n".join(result)


def janet_expr(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return "n" if node.id == "n" else "v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"(get v_{node.value.id} {janet_expr(node.slice)})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "mod"}[type(node.op)]
        return f"({op} {janet_expr(node.left)} {janet_expr(node.right)})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"(math/floor (/ {janet_expr(node.args[0])} {janet_expr(node.args[1])}))"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        a, b = janet_expr(node.left), janet_expr(node.comparators[0])
        if isinstance(node.ops[0], ast.NotEq): return f"(not (= {a} {b}))"
        op = {ast.Eq: "=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}[type(node.ops[0])]
        return f"({op} {a} {b})"
    if isinstance(node, ast.BoolOp):
        op = "and" if isinstance(node.op, ast.And) else "or"
        return f"({op} " + " ".join(janet_expr(x) for x in node.values) + ")"
    raise ValueError(ast.dump(node))


def janet():
    algorithms = json.loads(cg.DSL_PATH.read_text())
    expr = lambda s: janet_expr(cg.parse_dsl_expression(s))
    out = []
    for item in algorithms:
        body = [s.strip() for s in item["body"].splitlines() if s.strip()]
        names = set()
        for line in body:
            m = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if m: names.add(m.group(2))
        out.append(f"(defn e_{item['id']} [n]")
        out += [f"  (var v_{name} 0)" for name in sorted(names)]
        depth, blocks = 1, []
        for line in body:
            pad = "  " * depth
            if line == "end":
                kind, name = blocks.pop()
                if kind == "for": out.append(pad + f"(set v_{name} (+ v_{name} 1))")
                depth -= 1
                out.append("  " * depth + ("))" if kind == "if" else ")"))
                continue
            if line == "else":
                out.append("  " * (depth - 1) + ") (do")
                continue
            m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
            if m:
                _, name, size = m.groups()
                out.append(pad + f"(set v_{name} (array/new-filled {expr(size)} 0))")
                continue
            m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
            if m:
                name, start, end = m.groups()
                out.append(pad + f"(set v_{name} {expr(start)})")
                out.append(pad + f"(while (< v_{name} {expr(end)})")
                blocks.append(("for", name)); depth += 1
                continue
            m = re.fullmatch(r"(if|while)\s+(.+)", line)
            if m:
                kind, cond = m.groups()
                out.append(pad + (f"(if {expr(cond)} (do" if kind == "if" else f"(while {expr(cond)}"))
                blocks.append((kind, None)); depth += 1
                continue
            if line.startswith("return "):
                out.append(pad + expr(line[7:]))
                continue
            if line.startswith("let "): line = line[4:]
            left, right = line.split("=", 1)
            m = re.fullmatch(r"(\w+)\[(.+)\]", left.strip())
            if m:
                out.append(pad + f"(put v_{m.group(1)} {expr(m.group(2))} {expr(right.strip())})")
            else:
                out.append(pad + f"(set {expr(left.strip())} {expr(right.strip())})")
        if blocks: raise ValueError("unclosed Janet block")
        out += [")", ""]
    out.append("(def events @{" + " ".join(f'"{x["id"]}" e_{x["id"]}' for x in algorithms) + "})")
    out += ['(defn main [& args]',
            '  (def event (get events (get args 1)))',
            '  (def n (scan-number (get args 2)))',
            '  (print (event n)))', ""]
    return "\n".join(out)


