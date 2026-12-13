#!/usr/bin/env python3
"""Generate per-topic MCQ banks + quiz app payload. Usage: python generate.py [--only t01] [--count 100]"""
import argparse, importlib, json, random, sys
from pathlib import Path
HERE = Path(__file__).parent
SEEDS = {"t02": "t02x", "t05": "t05x", "t11": "t11-1"}
TOPICS_META = [
    ('t01', 'How a Program Comes to Life', 'Compilation, linking, translation units, ODR, initialization order'),
    ('t02', 'Objects, Types and Values', 'Object model, conversions, promotions, overflow, value categories'),
    ('t03', 'Pointers and References', 'Lifetimes, dangling references, pointer arithmetic, const'),
    ('t04', 'Memory: Stack, Heap and Everything Between', 'Storage durations, allocation, alignment, placement new'),
    ('t05', 'RAII and Smart Pointers', 'unique_ptr, shared_ptr, weak_ptr, custom deleters, cycles'),
    ('t06', 'Move Semantics', 'Value categories, Rule of 0/3/5, noexcept moves, forwarding'),
    ('t07', 'Exceptions and Error Handling', 'Guarantees, noexcept, expected, slicing, unwinding'),
    ('t08', 'Classes and Object-Oriented Design', 'Construction order, virtual dispatch, slicing, operators'),
    ('t09', 'Templates and Generic Programming', 'Deduction, two-phase lookup, concepts, CRTP, ADL'),
    ('t10', 'The Standard Library as a Toolkit', 'Containers, iterator invalidation, lambdas, ranges, SSO'),
    ('t11', 'Threads and Shared Data', 'Mutexes, condition variables, deadlock, futures'),
    ('t12', 'The Memory Model and Atomics', 'Happens-before, memory orders, fences, ABA'),
    ('t13', 'Caches and the Cost of Memory', 'Cache lines, false sharing, SoA/AoS, vectorization'),
    ('t14', 'Low-Latency Systems', 'Zero-allocation hot paths, jitter, percentiles, pinning'),
    ('t15', 'Debugging and the Tools That Find Bugs', 'Sanitizers, gdb, perf, valgrind, fuzzing'),
    ('t16', 'Design Patterns and Idioms', 'PIMPL, Strategy, type erasure, copy-and-swap, NVI'),
    ('t17', 'Systems Programming on Linux', 'epoll, signals, mmap/shm, ELF, dlopen'),
    ('t18', 'Architecture at Scale', 'Sharding, backpressure, observability, graceful shutdown'),
]

def validate_topic(tid, qs, want):
    errs, pos = [], [0,0,0,0]
    if len(qs) != want: errs.append(f"{tid}: expected {want}, got {len(qs)}")
    stems, ids = set(), set()
    for i, q in enumerate(qs):
        tag = f"{tid}#{i+1}"
        if q.get("id") in ids: errs.append(f"{tag}: dup id")
        ids.add(q.get("id"))
        s = (q.get("stem") or "").strip()
        if not s: errs.append(f"{tag}: empty stem")
        if s in stems: errs.append(f"{tag}: dup stem")
        stems.add(s)
        opts = q.get("options") or []
        if len(opts) != 4 or any(not (o or "").strip() for o in opts): errs.append(f"{tag}: need 4 options")
        elif len(set(o.strip().lower() for o in opts)) != 4: errs.append(f"{tag}: dup option")
        ci = q.get("correct")
        if ci not in (0,1,2,3): errs.append(f"{tag}: bad correct")
        else: pos[ci] += 1
        if not (q.get("explanation") or "").strip(): errs.append(f"{tag}: empty expl")
        ww = q.get("whyWrong") or []
        if len(ww) != 3 or any(not (w or "").strip() for w in ww): errs.append(f"{tag}: need 3 whyWrong")
        if q.get("difficulty") not in ("easy","medium","hard"): errs.append(f"{tag}: bad diff")
    if want >= 8:
        exp = want/4
        for pi, c in enumerate(pos):
            if abs(c-exp) > max(3, 0.08*want): errs.append(f"{tid}: pos {pi}={c} vs {exp}")
    return errs, pos

def reshuffle(qs, tid):
    rng = random.Random(SEEDS.get(tid, tid + "-2026"))
    for q in qs:
        order = list(range(4)); rng.shuffle(order)
        old_opts, old_correct = q["options"], q["correct"]
        ww = {}; k = 0
        for oi in range(4):
            if oi == old_correct: continue
            ww[oi] = q["whyWrong"][k]; k += 1
        q["options"] = [old_opts[i] for i in order]
        q["correct"] = order.index(old_correct)
        q["whyWrong"] = [ww[oi] for oi in order if oi != old_correct]
    return qs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--pages", default=r"C:\GitHub\Pages\cpp-mcqs")
    args = ap.parse_args()
    want_only = [s.strip() for s in args.only.split(",") if s.strip()] or None
    datapath = HERE / "data"; datapath.mkdir(parents=True, exist_ok=True)
    pages = Path(args.pages); pages.mkdir(parents=True, exist_ok=True)
    errors, all_topics, grand = [], [], 0
    for tid, name, desc in TOPICS_META:
        if want_only and tid not in want_only: continue
        try: mod = importlib.import_module(f"banks_{tid}")
        except ImportError as e: print(f"SKIP {tid}: {e}"); continue
        qs = [dict(q) for q in mod.QUESTIONS]
        for q in qs: q["topic"] = tid; q["topicName"] = name
        qs = reshuffle(qs, tid)
        errs, pos = validate_topic(tid, qs, args.count); errors += errs
        diff = {}
        for q in qs: diff[q.get("difficulty")] = diff.get(q.get("difficulty"),0)+1
        print(f"{tid} {name}: {len(qs)} q ABCD={pos} diff={diff}" + (f" ERRORS={len(errs)}" if errs else " OK"))
        (datapath / f"{tid}.json").write_text(json.dumps({"topic":tid,"name":name,"description":desc,"questions":qs}, ensure_ascii=False, indent=1), encoding="utf-8")
        all_topics.append({"id":tid,"name":name,"description":desc,"total":len(qs),"questions":qs}); grand += len(qs)
    if errors:
        print("VALIDATION FAILED:")
        [print(" -", e) for e in errors]; sys.exit(1)
    payload = {"version":1,"topics":[{"id":t["id"],"name":t["name"],"description":t["description"],"total":t["total"]} for t in all_topics],"questions":[q for t in all_topics for q in t["questions"]]}
    (HERE / "site_data.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    qp = pages / "questions.js"
    qp.write_text("window.LEAP_QUIZ_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"TOTAL {grand} MCQs across {len(all_topics)} topics.")
    print(f"Wrote site_data.json and {qp} ({qp.stat().st_size/1024:.0f} KB)")

if __name__ == "__main__": main()
