#!/usr/bin/env python3
"""Assemble compact bank files from pipe-delimited spec text.

Input:  banks_<topic>.txt next to this script. Lines starting with '#'
are comments; blank lines ignored. Two record kinds:

HW | stem | correct | w1|w2|w3 (pipe) | explanation | ww1|ww2|ww3 | diff
F  | template | A|B|C|D | explA|explB|explC|explD | whyA|whyB|whyC|whyD |
     case1|case2|... (cases in A,B,preview blocks of 4: i%4 == correct) | diff

Output: banks_<topic>.py with SPECS list literal (repr-based, safe).
Run: python assemble.py t05 t06 ...
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
LIMITS = {"t05": 100, "t06": 100, "t07": 100, "t08": 100, "t09": 100, "t10": 100, "t11": 100, "t12": 100, "t13": 100, "t14": 100, "t15": 100, "t16": 100, "t17": 100, "t18": 100}


def emit(topic):
    txt = (HERE / f"banks_{topic}.txt").read_text(encoding="utf-8")
    specs = []
    specs_all = specs
    for raw in txt.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        kind = parts[0]
        if kind == "HW":
            # HW | stem | correct | w1 | w2 | w3 | expl | ww1 | ww2 | ww3 | diff
            if len(parts) == 10:  # tolerate one missing whyWrong (pad loudly)
                print(f"WARN {topic}: HW with 10 fields, padding: {raw[:70]}")
                parts.insert(9, "(see main explanation)")
            assert len(parts) == 11, (topic, raw[:80], len(parts))
            _, stem, correct, w1, w2, w3, expl, ww1, ww2, ww3, diff = parts
            specs.append(("HW", stem, correct, f"{w1}|{w2}|{w3}", expl,
                          f"{ww1}|{ww2}|{ww3}", diff))
        elif kind == "F":
            # F | tmpl | A | B | C | D | eA | eB | eC | eD | wA | wB | wC | wD |
            #   cases... | diff   (diff is the LAST field; anything after the
            #   case list that isn't a difficulty is treated as a stray tail
            #   from a bad join - strip trailing non-diff fields defensively)
            assert len(parts) >= 15, (topic, raw[:80], len(parts))
            tmpl = parts[1]
            pool = parts[2:6]
            expl = parts[6:10]
            why = parts[10:14]
            # locate the difficulty token: last field that is a difficulty
            diff = None
            for j in range(len(parts) - 1, 13, -1):
                if parts[j] in ("easy", "medium", "hard"):
                    diff = parts[j]
                    cases = parts[14:j]
                    break
            assert diff is not None, (topic, raw[:80])
            assert len(pool) == 4 and len(expl) == 4 and len(why) == 4
            assert len(cases) % 4 == 0, (topic, raw[:80], len(cases))
            specs.append(("F", tmpl, "|".join(pool), "|".join(expl),
                          "|".join(why), "|".join(cases), diff))
        else:
            raise ValueError(f"bad kind {kind!r} in {topic}: {raw[:80]}")
    limit = LIMITS.get(topic)
    if limit:
        total = sum(1 if s[0] == "HW" else len(s[5].split("|"))
                    for s in specs_all)
        assert total >= limit, (topic, total, limit)
        # Pass 1: take whole families (whole ABCD blocks) in order.
        # Pass 2: top up with HW specs in order. Preserves author intent.
        need, picked = limit, []
        for s in specs_all:
            if s[0] != "F" or need < 4:
                continue
            cases = s[5].split("|")
            take = min(len(cases), need)
            take -= take % 4
            if take >= 4:
                picked.append((s, take)); need -= take
        # rebuild picked families with trimmed case lists:
        rebuilt = []
        for s, take in picked:
            cases = s[5].split("|")[:take]
            rebuilt.append((s[0], s[1], s[2], s[3], s[4],
                            "|".join(cases), s[6]))
        for s in specs_all:
            if need <= 0:
                break
            if s[0] == "HW":
                rebuilt.append(s); need -= 1
        assert need == 0, (topic, need)
        specs_all = rebuilt
        specs = rebuilt
    out = HERE / f"banks_{topic}.py"
    body = ['# AUTO-GENERATED from banks_%s.txt by assemble.py - edit the .txt'
            % topic,
            'from qhelp import build_compact', '', 'SPECS = [']
    for s in specs:
        body.append("    %r," % (s,))
    body += [']', 'QUESTIONS = build_compact(%r, SPECS)' % topic, '']
    out.write_text("\n".join(body), encoding="utf-8")
    print(f"{topic}: {len(specs)} specs -> {out.name}")


if __name__ == "__main__":
    for t in sys.argv[1:]:
        emit(t)
