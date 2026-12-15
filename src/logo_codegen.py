"""Generate Berkeley Logo procedures from scoped championship C# output."""
import ast
import json
import re
import sys
from pathlib import Path
from next_codegen import methods
import championship_codegen as cg


def value(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return str(node.value)
    if isinstance(node, ast.Name):
        return ":" + node.id
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
        return f"(item {value(node.slice)} :{node.value.id})"
    if isinstance(node, ast.BinOp):
        a, b = value(node.left), value(node.right)
        if isinstance(node.op, (ast.Div, ast.FloorDiv)):
            return f"(int (quotient {a} {b}))"
        if isinstance(node.op, ast.Mod):
            return f"(remainder {a} {b})"
        op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}[type(node.op)]
        return f"({a} {op} {b})"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        op = {ast.Eq:"=", ast.NotEq:"<>", ast.Lt:"<", ast.LtE:"<=", ast.Gt:">", ast.GtE:">="}[type(node.ops[0])]
        if isinstance(node.ops[0], ast.NotEq):
            return f"(not (equalp {value(node.left)} {value(node.comparators[0])}))"
        return f"({value(node.left)} {op} {value(node.comparators[0])})"
    raise ValueError(ast.dump(node))


def parse(text):
    return ast.parse(text.replace("&&", " and ").replace("||", " or ").strip(), mode="eval").body


def expr(text):
    return value(parse(text))


def render():
    lines = ["to olzeros :size", 'localmake "a (array :size 0)', 'localmake "i 0',
             'repeat :size [setitem :i :a 0 make "i (:i + 1)]',
             "output :a", "end", ""]
    conditions = []
    serial = 0

    def condition(text):
        nonlocal serial
        node = parse(text)
        def guards(n):
            if isinstance(n, ast.BoolOp):
                result = []
                for part in n.values:
                    result.extend(guards(part))
                return result
            return [n]
        if not isinstance(node, ast.BoolOp):
            return value(node)
        serial += 1
        name = "olcond" + str(serial)
        # Logo uses dynamic scope. The calling event owns these variables.
        def emit_bool(n):
            nonlocal serial
            if not isinstance(n, ast.BoolOp):
                return value(n)
            serial += 1
            child = "olcond" + str(serial)
            body = []
            for part in n.values:
                term = emit_bool(part)
                body.append(('if not ' + term + ' [output "false]') if isinstance(n.op, ast.And)
                            else ('if ' + term + ' [output "true]'))
            body.append('output "true' if isinstance(n.op, ast.And) else 'output "false')
            conditions.extend(["to " + child, *body, "end", ""])
            return "(" + child + ")"
        # Build the outer procedure using the same guarded expression logic.
        body = []
        for part in node.values:
            term = emit_bool(part)
            body.append(('if not ' + term + ' [output "false]') if isinstance(node.op, ast.And)
                        else ('if ' + term + ' [output "true]'))
        body.append('output "true' if isinstance(node.op, ast.And) else 'output "false')
        conditions.extend(["to " + name, *body, "end", ""])
        return "(" + name + ")"

    raw = methods()
    groups, current = [], []
    for line in raw:
        if re.fullmatch(r"\s*static int e_\w+\(int n\) \{", line):
            if current:
                raise ValueError("unclosed method")
            current = [line.strip()]
        elif current:
            current.append(line.strip())
            if line.strip() == "}" and sum(x.count("{")-x.count("}") for x in current) == 0:
                groups.append(current)
                current = []
    if current:
        raise ValueError("unclosed method")
    for group in groups:
        name = re.search(r"int (e_\w+)", group[0]).group(1)
        locals_ = set()
        for line in group[1:]:
            m = re.match(r"(?:int(?:\[\])?|for \(int) (\w+)", line)
            if m:
                locals_.add(m.group(1))
        lines.append("to " + name + " :n")
        lines.extend('local "' + var for var in sorted(locals_))
        blocks = []
        for line in group[1:-1]:
            if not line:
                continue
            m = re.fullmatch(r"int\[\] (\w+) = new int\[(.*)\];", line)
            if m:
                lines.append('make "' + m.group(1) + " (olzeros " + expr(m.group(2)) + ")")
                continue
            m = re.fullmatch(r"for \(int (\w+) = (.*); \1 < (.*); \+\+\1\) \{", line)
            if m:
                var, start, stop = m.groups()
                lines.extend(['make "' + var + " " + expr(start),
                              "while [:" + var + " < " + expr(stop) + "] ["])
                blocks.append(("for", var))
                continue
            m = re.fullmatch(r"(if|while) \((.*)\) \{", line)
            if m:
                kind, test = m.groups()
                cond = condition(test)
                lines.append(("ifelse " + cond + " [") if kind == "if" else ("while [" + cond + "] ["))
                blocks.append((kind, None))
                continue
            if line == "} else {":
                if not blocks or blocks[-1][0] != "if":
                    raise ValueError("unmatched else")
                blocks[-1] = ("else", None)
                lines.append("] [")
                continue
            if line == "}":
                kind, var = blocks.pop()
                if kind == "for":
                    lines.append('make "' + var + " (:" + var + " + 1)")
                lines.append("] []" if kind == "if" else "]")
                continue
            if line.startswith("return "):
                lines.append("output " + expr(line[7:-1]))
                continue
            line = re.sub(r"^int ", "", line).removesuffix(";")
            left, right = line.split(" = ", 1)
            node = parse(left)
            if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
                lines.append("setitem " + value(node.slice) + " :" + node.value.id + " " + expr(right))
            elif isinstance(node, ast.Name):
                lines.append('make "' + node.id + " " + expr(right))
            else:
                raise ValueError("invalid assignment " + left)
        if blocks:
            raise ValueError("unclosed blocks")
        lines.extend(["end", ""])
    lines = conditions + lines
    lines.extend(['make "event first :command.line', 'make "n (0 + last :command.line)'])
    for event in json.loads(cg.SPEC_PATH.read_text())["events"]:
        lines.append(f'if :event = "{event} [(print (e_{event} :n))]')
    lines.extend(["bye", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(), encoding="utf-8")
