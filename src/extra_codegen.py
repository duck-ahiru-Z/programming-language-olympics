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
    raise ValueError(target)
