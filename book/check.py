#!/usr/bin/env python3
"""Compile and run every ```{.cpp .check} / {.cpp .check23} block with GCC and Clang."""
import pathlib, re, subprocess, sys, tempfile
src = pathlib.Path(__file__).parent / "src"
fails = 0; n = 0
only = sys.argv[1:]
for f in sorted(src.glob("*.md")):
    if only and f.stem not in only: continue
    for m in re.finditer(r"```\{\.cpp \.(check23|check)\}\n(.*?)```", f.read_text(), re.S):
        n += 1
        std = "c++23" if m.group(1) == "check23" else "c++20"
        with tempfile.TemporaryDirectory() as d:
            c = pathlib.Path(d) / "t.cpp"; c.write_text(m.group(2))
            for cxx in ("g++", "clang++"):
                if cxx == "clang++" and std == "c++23": continue
                exe = pathlib.Path(d) / ("a" + cxx[:1])
                r = subprocess.run([cxx, f"-std={std}", "-Wall", "-Wextra", "-Werror", "-O1", "-pthread", "-fsanitize=address,undefined", str(c), "-o", str(exe)], capture_output=True, text=True)
                if r.returncode:
                    fails += 1; print(f"FAIL compile {f.name} block {n} {cxx}:\n{r.stderr[:1500]}"); continue
                r = subprocess.run([str(exe)], capture_output=True, text=True, timeout=20)
                if r.returncode:
                    fails += 1; print(f"FAIL run {f.name} block {n} {cxx} rc={r.returncode}\n{r.stdout[:300]}{r.stderr[:800]}")
print(f"{n} blocks checked, {fails} failures")
sys.exit(1 if fails else 0)
