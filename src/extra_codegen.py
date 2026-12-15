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


def gleam_expr(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int): return str(node.value)
    if isinstance(node, ast.Name): return "s.n" if node.id == "n" else "s.v_" + node.id
    if isinstance(node, ast.Subscript):
        return f"get(s.a_{node.value.id}, {{ {gleam_expr(node.slice)} + 1 }})"
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Mod: "%"}[type(node.op)]
        return f"{{ {gleam_expr(node.left)} {op} {gleam_expr(node.right)} }}"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "div":
        return f"{{ {gleam_expr(node.args[0])} / {gleam_expr(node.args[1])} }}"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}[type(node.ops[0])]
        return f"{{ {gleam_expr(node.left)} {op} {gleam_expr(node.comparators[0])} }}"
    if isinstance(node, ast.BoolOp):
        op = " && " if isinstance(node.op, ast.And) else " || "
        return "{ " + op.join(gleam_expr(x) for x in node.values) + " }"
    raise ValueError(ast.dump(node))


def gleam():
    algorithms = json.loads(cg.DSL_PATH.read_text())
    expr = lambda text: gleam_expr(cg.parse_dsl_expression(text))
    out = [
        "pub type Buffer",
        '@external(erlang, "atomics", "new") fn buffer(n: Int, options: List(Int)) -> Buffer',
        '@external(erlang, "atomics", "get") fn get(b: Buffer, i: Int) -> Int',
        '@external(erlang, "atomics", "put") fn put(b: Buffer, i: Int, v: Int) -> Nil',
        '@external(erlang, "init", "get_plain_arguments") fn args() -> List(List(Int))',
        '@external(erlang, "unicode", "characters_to_binary") fn text(s: List(Int)) -> String',
        '@external(erlang, "erlang", "list_to_integer") fn number(s: List(Int)) -> Int',
        '@external(erlang, "io", "put_chars") fn output(s: String) -> Nil',
        '@external(erlang, "erlang", "integer_to_binary") fn decimal(n: Int) -> String',
        "fn make_buffer(n: Int) -> Buffer { buffer(case n { 0 -> 1 _ -> n }, []) }",
    ]
    for item in algorithms:
        event = item["id"]
        typename = "State" + "".join(p.capitalize() for p in event.split("_"))
        lines = [line.strip() for line in item["body"].splitlines() if line.strip()]
        arrays, variables = set(), set()
        for line in lines:
            m = re.match(r"(array|byte|let|for)\s+(\w+)", line)
            if m: (arrays if m.group(1) in ("array", "byte") else variables).add(m.group(2))
        if arrays & variables or "n" in arrays | variables: raise ValueError("name collision " + event)
        fields = ["n: Int"] + [f"v_{v}: Int" for v in sorted(variables)] + [f"a_{v}: Buffer" for v in sorted(arrays)]
        out.append(f"type {typename} {{ {typename}(" + ", ".join(fields) + ") }")

        def parse_block(pos):
            block = []
            while pos < len(lines) and lines[pos] not in ("end", "else"):
                line = lines[pos]; pos += 1
                if line.startswith("for ") or line.startswith("if ") or line.startswith("while "):
                    body, pos = parse_block(pos)
                    other = []
                    if pos < len(lines) and lines[pos] == "else":
                        other, pos = parse_block(pos + 1)
                    if pos >= len(lines) or lines[pos] != "end": raise ValueError("unclosed " + event)
                    pos += 1
                    block.append((line, body, other))
                else: block.append((line, None, None))
            return block, pos

        block, end = parse_block(0)
        if end != len(lines): raise ValueError("unexpected end " + event)
        nodes = []
        def add(node):
            nodes.append(node)
            return len(nodes) - 1
        def call(idx, state="s"):
            return f"step_{event}_{idx}({state})"
        def update(field, value, nxt):
            return call(nxt, f"{typename}(..s, {field}: {value})")
        def compile_block(block, nxt):
            for line, body, other in reversed(block):
                if line.startswith("return "):
                    nxt = add(expr(line[7:])); continue
                if line.startswith("for "):
                    m = re.fullmatch(r"for\s+(\w+)\s+(.+?)\s*;\s*(.+)", line)
                    name, start, stop = m.groups()
                    cond = add("")
                    inc = add(update("v_" + name, f"{{ s.v_{name} + 1 }}", cond))
                    entry = compile_block(body, inc)
                    nodes[cond] = f"case s.v_{name} < {expr(stop)} {{ True -> {call(entry)} False -> {call(nxt)} }}"
                    nxt = add(update("v_" + name, expr(start), cond)); continue
                if line.startswith("if ") or line.startswith("while "):
                    kind, condition = line.split(" ", 1)
                    cond = add("")
                    yes = compile_block(body, cond if kind == "while" else nxt)
                    no = compile_block(other, nxt) if other else nxt
                    nodes[cond] = f"case {expr(condition)} {{ True -> {call(yes)} False -> {call(no)} }}"
                    nxt = cond; continue
                m = re.fullmatch(r"(array|byte)\s+(\w+)\s+(.+)", line)
                if m:
                    _, name, size = m.groups()
                    nxt = add(update("a_" + name, f"make_buffer({expr(size)})", nxt)); continue
                if line.startswith("let "): line = line[4:]
                left, right = line.split("=", 1); left, right = left.strip(), right.strip()
                m = re.fullmatch(r"(\w+)\[(.+)\]", left)
                if m:
                    name, index = m.groups()
                    nxt = add(f"{{ let _ = put(s.a_{name}, {expr(index)} + 1, {expr(right)}) {call(nxt)} }}")
                else:
                    nxt = add(update("v_" + left, expr(right), nxt))
            return nxt
        entry = compile_block(block, -1)
        for i, body in enumerate(nodes):
            if body.startswith("{ "): out.append(f"fn step_{event}_{i}(s: {typename}) -> Int {body}")
            else: out.append(f"fn step_{event}_{i}(s: {typename}) -> Int {{ {body} }}")
        init = ["n: n"] + [f"v_{v}: 0" for v in sorted(variables)] + [f"a_{v}: dummy" for v in sorted(arrays)]
        out.append(f"fn e_{event}(n: Int) -> Int {{")
        if arrays: out.append("  let dummy = make_buffer(1)")
        out.append(f"  {call(entry, typename + '(' + ', '.join(init) + ')')}")
        out.append("}")
    out += ["pub fn main() {", "  let assert [event, n] = args()",
            "  let n = number(n)", "  let result = case text(event) {"]
    out += [f'    "{item["id"]}" -> e_{item["id"]}(n)' for item in algorithms]
    out += ['    _ -> panic as "unknown event"', "  }", '  let _ = output(decimal(result) <> "\\n")', "  Nil", "}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("target", choices=["vala", "odin", "chapel", "wren", "janet", "gleam"])
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(gleam() if args.target == "gleam" else janet() if args.target == "janet" else c_family(args.target), encoding="utf-8")
