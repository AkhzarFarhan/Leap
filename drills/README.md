# Debug Drills

Small, self-contained programs extracted from (fictional) LEAP incidents. Each one is broken in a
way that is realistic for L2 / real-time C++ code. Some crash, some hang, some give wrong numbers,
some look perfectly fine until the right tool is pointed at them.

You are the on-call engineer. For each drill:

1. **Reproduce** the symptom exactly as described.
2. **Diagnose** with tools, not by staring at code. The point is to build tool reflexes:
   ASan, UBSan, TSan, LSan, libFuzzer, gdb, `perf`, `valgrind`, linker diagnostics.
   (If you spot the bug by reading, still prove it with a tool.)
3. **Write an RCA** in `drills/NN-name/RCA.md` using the template below.
4. **Fix** it with the smallest correct change, then fix it *properly* (the design change that
   makes this class of bug impossible or detectable). Both go in the RCA.
5. **Guard** it: add the build flag, test, assertion, or lint rule that would have caught it in CI.

Do the drill listed for a milestone *before* you start that milestone's coding.

| # | Drill | Symptom (short) | Milestone |
|---|-------|-----------------|-----------|
| 01 | [retx-ghosts](01-retx-ghosts/) | Field crashes after UE attach; lab is clean | M00 / M02 |
| 02 | [ten-second-curse](02-ten-second-curse/) | Error burst every 10.24 s | M01 |
| 03 | [release-hang](03-release-hang/) | Debug build fine, Release hangs or reports zero | M00 / M07 |
| 04 | [parallel-slowdown](04-parallel-slowdown/) | More carriers in parallel → slower | M08 |
| 05 | [fuzz-me](05-fuzz-me/) | Passes unit tests; fuzz team says it crashes | M03 |
| 06 | [crash-before-main](06-crash-before-main/) | Field build segfaults before `main()` | M10 |
| 07 | [friday-freeze](07-friday-freeze/) | Cell freezes during O&M changes, rarely | M07 |
| 08 | [hot-reload-crash](08-hot-reload-crash/) | Crash when hot-swapping a scheduler plugin | M10 |
| 09 | [slow-admission](09-slow-admission/) | Admission latency spikes; memory 2× budget | M02 |
| 10 | [half-configured](10-half-configured/) | "Rejected" reconfigurations change the UE anyway | M11 |
| 11 | [flag-day](11-flag-day/) | `stack smashing detected` in code that looks correct | M10 |

## Ground rules

- Build each drill out-of-tree: `cmake -S drills/NN-name -B build/drills/NN && cmake --build build/drills/NN`.
- The provided `CMakeLists.txt` files deliberately contain **no** sanitizer or debug flags. Working
  out how to add them (`-DCMAKE_CXX_FLAGS=...`, `CMAKE_BUILD_TYPE`, link flags) is part of the drill.
- Some sanitizers need Clang's runtime (`libclang-rt-<ver>-dev` on Ubuntu) and TSan may need
  `setarch -R` on recent kernels. Fixing your toolchain is part of the job too.
- Don't open the `<details>` hints until you've spent at least 30 minutes on your own.
- Several drills hide **more than one** defect. The reviewer will ask about all of them.
- `.answer-key.b64` is the reviewer's grading key. Decoding it before your RCA is reviewed throws
  the drill away.
- To submit, commit `drills/NN-name/RCA.md` (and your fix) and ask: **"Review drill NN"**.

## RCA template (`RCA.md`)

```markdown
# RCA: <drill name>

## Symptom
What was observed, with exact output. How you reproduced it (command lines).

## Detection
Which tool found it, the exact command line, and the relevant part of the report.
Why didn't the plain build/test catch it?

## Root cause
The defect in one paragraph. Reference the C++ rule involved (cppreference / standard section).
Why does it *sometimes* work?

## Minimal fix
The diff and why it is sufficient.

## Proper fix
The design change that makes this class of bug impossible or loud. Trade-offs.

## Prevention
What you add to CI / code review checklist / coding guidelines so it never ships again.

## Other defects found
Anything else wrong in the drill (there usually is).
```
