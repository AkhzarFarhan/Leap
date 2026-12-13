"""Shared helpers for MCQ bank modules.

Convention: bank Q() calls pass options as (correct, wrong1, wrong2, wrong3)
and whyWrong entries aligned by position to (wrong1, wrong2, wrong3).
generate.py deterministically reshuffles option order per topic and
re-aligns whyWrong, so the stored 'correct' index varies across questions.
"""

def make(prefix, start=0):
    state = {"n": start}

    def Q(stem, correct, w1, w2, w3, expl, ww1, ww2, ww3, diff="medium"):
        state["n"] += 1
        return {
            "id": f"{prefix}-{state['n']:03d}",
            "stem": stem,
            "options": [correct, w1, w2, w3],
            "correct": 0,
            "explanation": expl,
            "whyWrong": [ww1, ww2, ww3],
            "difficulty": diff,
        }

    return Q


def family(qlist, Q, stem_template, pool, expl, why, cases, diff="medium"):
    """Append classification questions: stem_template contains {c} for the clause.

    pool: 4 labels; the correct label varies per case, wrongs are the other 3.
    expl/why: dicts keyed by label.
    cases: EITHER list of (clause, correct_label) tuples, OR list of plain
    clause strings in which case i (0-based) gets correct label pool[i % 4]
    (cyclic mode: order clause strings to match pool order).
    """
    for i, case in enumerate(cases):
        if isinstance(case, str):
            clause, label = case, pool[i % 4]
        else:
            clause, label = case
        wrongs = [x for x in pool if x != label]
        qlist.append(Q(
            stem_template.replace("{c}", clause),
            label, wrongs[0], wrongs[1], wrongs[2],
            expl[label], why[wrongs[0]], why[wrongs[1]], why[wrongs[2]], diff))
    return qlist


def build(prefix, parts):
    """parts: list of callables f(Qfamily, Q) -> list[question]."""
    Q = make(prefix, 0)
    out = []
    for fn in parts:
        out += fn(family, Q)
    return out


def part(*qs):
    """Wrap a literal question list as a part callable."""
    return lambda fam, Q: [Q(*q) for q in qs]


def build_compact(prefix, specs):
    """Compact bank builder.

    Family spec: ("F", stem_template_with_{c}, pool_pipe4, expl_pipe4,
                  why_pipe4, cases_pipeN, difficulty)
    Cases are taken in order; case i's correct label is pool[i % 4], so
    author cases in repeating A,B,C,D blocks. expl/why align with pool.
    HW spec: ("HW", stem, correct, wrongs_pipe3, expl, whys_pipe3, difficulty)
    Fields are separated by "|" and must not contain "|".
    """
    Q = make(prefix, 0)
    out = []
    for spec in specs:
        if spec[0] == "HW":
            _, stem, correct, wrongs, expl, whys, diff = spec
            w = wrongs.split("|")
            out.append(Q(stem, correct, w[0], w[1], w[2], expl,
                         *whys.split("|"), diff))
        else:
            _, tmpl, pool_s, expl_s, why_s, cases_s, diff = spec
            pool = pool_s.split("|")
            expl = dict(zip(pool, expl_s.split("|")))
            why = dict(zip(pool, why_s.split("|")))
            family(out, Q, tmpl, pool, expl, why,
                   [c.strip() for c in cases_s.split("|")], diff)
    return out

