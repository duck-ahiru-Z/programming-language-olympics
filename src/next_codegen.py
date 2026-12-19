"""Generate Pike and Ring implementations from the scoped C# emitter."""
import ast
import json
import re
from pathlib import Path
import championship_codegen as cg


def ring_expr(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Subscript):
        return f"{ring_expr(node.value)}[({ring_expr(node.slice)})+1]"
    if isinstance(node, ast.BinOp):
        a, b = ring_expr(node.left), ring_expr(node.right)
        if isinstance(node.op, (ast.Div, ast.FloorDiv)):
            return f"floor(({a})/({b}))"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mult:"*", ast.Mod:"%"}[type(node.op)]
        return f"({a}{op}{b})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"!=", ast.Lt:"<", ast.LtE:"<=", ast.Gt:">", ast.GtE:">="}[type(node.ops[0])]
        return f"({ring_expr(node.left)} {op} {ring_expr(node.comparators[0])})"
    if isinstance(node, ast.BoolOp):
        op = " and " if isinstance(node.op, ast.And) else " or "
        return "(" + op.join(ring_expr(x) for x in node.values) + ")"
    raise ValueError(ast.dump(node))


def expression(text):
    return ring_expr(ast.parse(text.replace("&&", " and ").replace("||", " or ").strip(), mode="eval").body)


def methods():
    lines = cg.render_csharp().splitlines()
    stop = next(i for i, line in enumerate(lines) if "static void Main(" in line)
    return lines[2:stop]


def pike():
    out = []
    for line in methods():
        line = line.replace("static int e_", "int e_")
        m = re.fullmatch(r"(\s*)int\[\] (\w+) = new int\[(.*)\];", line)
        if m:
            pad, name, size = m.groups()
            line = f"{pad}array(int) {name} = allocate({size});"
        out.append(line)
    events = json.loads(cg.SPEC_PATH.read_text())["events"]
    out += ["int main(int argc, array(string) argv) {",
            "    if (argc != 3) return 2;", "    int n = (int)argv[2];", "    int result = 0;"]
    for event in events:
        out.append(f'    if (argv[1] == "{event}") result = e_{event}(n);')
    out += ['    write("%d\\n", result);', "    return 0;", "}", ""]
    return "\n".join(out)


def ring():
    out, blocks = [], []
    for raw in methods():
        line = raw.strip()
        if not line: continue
        m = re.fullmatch(r"static int (e_\w+)\(int n\) \{", line)
        if m:
            out.append(f"func {m.group(1)} n")
            blocks.append(("function", None))
            continue
        if line == "} else {":
            out.append("else")
            continue
        if line == "}":
            kind, increment = blocks.pop()
            if kind == "for":
                out.extend([f"{increment} = {increment}+1", "end"])
            elif kind == "while": out.append("end")
            elif kind == "if": out.append("ok")
            elif kind == "function": out.append("")
            continue
        m = re.fullmatch(r"int\[\] (\w+) = new int\[(.*)\];", line)
        if m:
            out.append(f"{m.group(1)} = list({expression(m.group(2))})")
            continue
        m = re.fullmatch(r"for \(int (\w+) = (.*); \1 < (.*); \+\+\1\) \{", line)
        if m:
            name, start, stop = m.groups()
            out.extend([f"{name} = {expression(start)}", f"while {name} < {expression(stop)}"])
            blocks.append(("for", name))
            continue
        m = re.fullmatch(r"(if|while) \((.*)\) \{", line)
        if m:
            out.append(m.group(1) + " " + expression(m.group(2)))
            blocks.append((m.group(1), None))
            continue
        if line.startswith("return "):
            out.append("return " + expression(line[7:-1]))
            continue
        line = re.sub(r"^int ", "", line).removesuffix(";")
        left, right = line.split(" = ", 1)
        out.append(expression(left) + " = " + expression(right))
    if blocks: raise ValueError("unclosed Ring blocks")
    events = json.loads(cg.SPEC_PATH.read_text())["events"]
    dispatch = ['if len(sysargv) != 4 return ok', 'n = number(sysargv[4])', 'result = 0']
    for event in events:
        dispatch.append(f'if sysargv[3] = "{event}" result = e_{event}(n) ok')
    dispatch.append('see result + nl')
    return "\n".join(dispatch + [""] + out)


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("target", choices=["pike", "ring"])
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text({"pike":pike, "ring":ring}[a.target](), encoding="utf-8")


if __name__ == "__main__":
    main()
