#!/usr/bin/env python3
"""Compile available participants and compare every registered case to CPython."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "src/championship.json").read_text())
def run(cmd, timeout=120):
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=timeout)
def source_hashes():
    paths={ROOT/"src/championship.json",ROOT/"src/championship_manifest.json",
           ROOT/"src/championship_algorithms.json",ROOT/"src/oracle_vectors.json",
           ROOT/"src/championship_codegen.py",ROOT/"src/championship_impl.py",
           ROOT/"scripts/check-championship.py",ROOT/"scripts/build-flang.py",ROOT/"src/champ-fsharp.fsproj",ROOT/"src/champ-csharp-dotnet.csproj",ROOT/"src/champ-vb.vbproj",ROOT/"scripts/build-objc.sh",ROOT/"scripts/run-mit-scheme.sh",ROOT/"scripts/build-objc.sh",ROOT/"scripts/build-objc-gcc.sh",ROOT/"scripts/run-postscript.sh",ROOT/"scripts/build-fennel.py",ROOT/"scripts/build-chibicc.sh"}
    paths.update(ROOT/x["source"] for x in json.loads((ROOT/"src/championship_manifest.json").read_text())["implementations"])
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}

def main():
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT/"build"/"verification.json").unlink(missing_ok=True)
    generated = run([sys.executable, "src/championship_codegen.py"])
    target_results=[run([sys.executable,"src/championship_codegen.py","--target",target])
                    for target in ("jsc","spidermonkey","mruby","livescript","fennel","modula","deno","quickjs","bash","v","typescript","coffee","emacs-lisp","postscript","chicken","vb","basic","mit-scheme","objc","sml","rust","nim","d","kotlin","csharp","fortran","scala","awk","ocaml","pascal","tcl","luajit","r","lisp","scheme","clojure","swift","dart","julia","zig","groovy","haxe","haskell","fsharp","erlang","elixir","ada","racket","forth","octave","crystal","raku","powershell","algol","prolog","rexx","cobol","icon")]
    if generated.returncode or any(x.returncode for x in target_results):
        print(generated.stderr or next((x.stderr for x in target_results if x.returncode),"")); return 1
    vectors=json.loads((ROOT/"src/oracle_vectors.json").read_text())
    for event,cases in vectors.items():
        for n,want in cases.items():
            r=run([sys.executable,"build/championship_generated.py",event,n])
            if r.returncode or r.stdout != f"{want}\n":
                print(f"Independent vector failed in generated Python: {event}/{n}")
                return 1
    references = {}
    for event, sizes in SPEC["events"].items():
        for n in sizes:
            ref = run([sys.executable, "build/championship_generated.py", event, str(n)])
            checked_in = run([sys.executable, "src/championship_impl.py", event, str(n)])
            if ref.returncode or checked_in.returncode or ref.stdout != checked_in.stdout:
                print(f"Python reference mismatch: {event}/{n}")
                return 1
            references[event, n] = ref.stdout
    passed, failed, skipped = [], [], []
    shard = os.environ.get("OLYMPICS_CHECK_SHARD", "0/1")
    try:
        index, count = map(int, shard.split("/"))
        if not 0 <= index < count:
            raise ValueError()
    except ValueError:
        raise SystemExit("OLYMPICS_CHECK_SHARD must be INDEX/COUNT with 0 <= INDEX < COUNT")
    participants = list(reversed(list(SPEC["languages"].items())))
    for position, (name, cfg) in enumerate(participants):
        if position % count != index:
            continue
        build = cfg.get("build")
        if build:
            if not shutil.which(build[0]):
                skipped.append((name, "missing " + build[0])); continue
            p = run(build, timeout=600)
            if p.returncode:
                print(f"FAIL {name}: compile\n{p.stderr[-4000:]}"); return 1
        command = cfg["run"]
        if command[0].startswith("./"):
            if not (ROOT / command[0][2:]).is_file():
                failed.append((name, "compiled output missing", "")); continue
        elif not shutil.which(command[0]):
            skipped.append((name, "missing " + command[0])); continue
        issue = None
        for event, sizes in SPEC["events"].items():
            for n in sizes:
                got = run([*command, event, str(n)])
                if got.returncode or got.stdout != references[event, n]:
                    issue = (event, n, got.stderr[-1000:] or got.stdout[-1000:]); break
            if issue: break
        if issue:
            failed.append((name, *issue)); print(f"FAIL {name}: {issue[0]}/{issue[1]}")
        else:
            passed.append(name); print(f"PASS {name}: all {len(SPEC['events'])} events and registered sizes")
    report={"schema":1,"method":"compile and compare every registered case to generated and checked-in Python; independent vectors checked separately",
            "shard":shard,"source_hashes":source_hashes(),"passed_runtimes":passed,"failed":failed,"skipped":skipped,
            "verified_event_count":len(SPEC["events"])}
    (ROOT/"build"/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Behavior-verified: {len(passed)}; failed: {len(failed)}; skipped: {len(skipped)}")
    if skipped:
        for row in skipped: print("SKIP", *row)
    if failed:
        for row in failed: print("DETAIL", *row)
        return 1
    return 0
if __name__ == "__main__": raise SystemExit(main())
