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


