"""Emit Squirrel implementations from the shared championship algorithms."""
import json
import re
import sys
from pathlib import Path
import championship_codegen as cg


def render():
    source = cg.render_csharp()
    lines = source.splitlines()
    stop = next(i for i, line in enumerate(lines) if "static void Main(" in line)
    result = []
    for raw in lines[2:stop]:
        line = raw.strip()
        pad = raw[:len(raw) - len(raw.lstrip())]
        match = re.fullmatch(r"static int (e_\w+)\(int n\) \{", line)
        if match:
            line = f"function {match.group(1)}(n) {{"
        else:
            match = re.fullmatch(r"int\[\] (\w+) = new int\[(.*)\];", line)
            if match:
                line = f"local {match.group(1)} = array({match.group(2)}, 0);"
            else:
                line = re.sub(r"\bint (\w+)", r"local \1", line)
        result.append(pad + line)
    events = json.loads(cg.SPEC_PATH.read_text())["events"]
    result += ["local n = vargv[1].tointeger();", "local result = 0;"]
    for i, event in enumerate(events):
        result.append(("if" if i == 0 else "else if") +
                      f' (vargv[0] == "{event}") {{ result = e_{event}(n); }}')
    result += ['else { throw "unknown event"; }', 'print(result.tostring() + "\\n");', ""]
    return "\n".join(result)


if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(), encoding="utf-8")
