#!/usr/bin/env python3
"""Build banks_tXX.py from specs_tXX.SPECS + specs_tXX.TF for topics 10-18.
Validates cyclic family case counts. Usage: python gen_remaining2.py t10 ...
"""
import importlib, sys
from pathlib import Path

HERE = Path(__file__).parent

def esc(s):
    return str(s).replace("|", "/")

def build(topic):
    mod = importlib.import_module(f"specs_{topic}")
    lines = [f"# t{topic[1:]} (auto from specs_{topic}.py via gen_remaining2.py)",
             "from qhelp import build_compact", ""]
    specs = []
    for e in mod.SPECS:
        if e[0] == "HW":
            _, stem, correct, wrongs, expl, whys, diff = e
            specs.append(("HW", esc(stem), esc(correct),
                          "|".join(map(esc, wrongs)), esc(expl),
                          "|".join(map(esc, whys)), diff))
        else:
            _, tmpl, pool, expls, whys, cases, diff = e
            assert len(pool) == 4 and len(expls) == 4 and len(whys) == 4
            assert len(cases) % 4 == 0, (topic, tmpl, len(cases))
            specs.append(("F", esc(tmpl), "|".join(map(esc, pool)),
                          "|".join(map(esc, expls)), "|".join(map(esc, whys)),
                          "|".join(map(esc, cases)), diff))
    tf = getattr(mod, "TF", [])
    for stmt, istrue in tf:
        if istrue:
            specs.append(("HW", esc(stmt), "True", "False|True only in this context|Implementation-defined",
                          "True by the standard rule for this topic.",
                          "The statement holds unconditionally.|No such qualification applies.|Specified, not vendor latitude.", "medium"))
        else:
            specs.append(("HW", esc(stmt), "False", "True|True only in this context|Implementation-defined",
                          "False: the opposite (or no such rule) applies.",
                          "Flatly false regardless of context.|No qualification rescues it.|Specified rules govern here.", "medium"))
    body = ['SPECS = [']
    for s in specs:
        body.append("    %r," % (s,))
    body += [']', f'QUESTIONS = build_compact("{topic}", SPECS)', '']
    out = HERE / f"banks_{topic}.py"
    out.write_text("\n".join(lines + body), encoding="utf-8")
    print(topic, "specs:", len(specs), "->", out.name)

if __name__ == "__main__":
    for t in sys.argv[1:]:
        build(t)
