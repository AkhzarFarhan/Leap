# Leap

*Ready for a big Leap.*

> **New: [The C++ Leap](book/README.md)**, a printable book that teaches the same C++ and systems
> topics by reading rather than by building. Read and print it at https://akhzarfarhan.github.io/Pages/cpp-leap/ in Chrome or Edge.
>
> **Also new: [C++ Tricky MCQs](https://akhzarfarhan.github.io/Pages/cpp-mcqs/)** — 1,800 tricky
> questions (100 per topic across 18 C++/systems topics) with explanations and why-wrong notes.
> Progress auto-saves in your browser (localStorage); export/import backs it up.

**LEAP** (*Low-latency Engine for Air-interface Packet scheduling*) is a training program
disguised as a product. You will build a **5G NR gNB MAC downlink scheduler with Carrier
Aggregation** in modern C++, starting from an empty directory. The finished system is
deterministic, real-time, multi-threaded, zero-allocation on the hot path, plugin-extensible and
fuzzed, and every milestone is reviewed as strictly as production code at a top-tier systems team.

The domain is L2 scheduling, which you already know. That's deliberate: domain knowledge is the
scaffolding, and **C++ and systems engineering are the subject**. You won't be fighting the
problem, so all of your attention goes to ownership, lifetimes, concurrency, memory layout,
linking, error handling and measurement. The domain is also a step up: NR rather than LTE.

## Start here

1. Read [**docs/PROBLEM.md**](docs/PROBLEM.md) once, end to end: the spec, requirements, wire
   formats and conformance rules. Don't design everything up front.
2. Read [**docs/REVIEW.md**](docs/REVIEW.md): how you'll be assessed, the rubric, and the hint
   ladder.
3. Do the drills for M00 ([01](drills/01-retx-ghosts/), [03](drills/03-release-hang/)), then
   start [**M00**](docs/milestones/M00-toolchain.md).
4. When a milestone is done, fill in its report ([template](docs/templates/MILESTONE_REPORT.md))
   and ask: **"Review M00"**. An AI reviewer follows
   [**docs/REVIEWER_RULEBOOK.md**](docs/REVIEWER_RULEBOOK.md), which [AGENTS.md](AGENTS.md) and
   [CLAUDE.md](CLAUDE.md) load automatically, so every session judges by the same standard.

## The journey

| # | Milestone | You'll mainly learn | Effort |
|---|---|---|---|
| [M00](docs/milestones/M00-toolchain.md) | Toolchain & Discipline | CMake targets, warnings, sanitizers, CI, the compilation pipeline | 1 wk |
| [M01](docs/milestones/M01-vocabulary-types.md) | Vocabulary Types & Compile-Time Tables | Strong types, `constexpr`/`consteval`, conversions, wraparound, compile-fail tests | 1.5–2 wk |
| [M02](docs/milestones/M02-memory-toolkit.md) | Memory & Ownership Toolkit | Lifetimes, placement new, pools, slot maps, smart pointers, `pmr`, move semantics, type erasure | 2 wk |
| [M03](docs/milestones/M03-untrusted-bytes.md) | Untrusted Bytes | Codecs without UB, `span`/`byte`/`bit_cast`, parsing, `expected` vs exceptions, fuzzing | 2 wk |
| [M04](docs/milestones/M04-single-cell-core.md) | Single-Cell MAC Core | OOP and interface design, state machines, Strategy/Factory, STL algorithms | 2–3 wk |
| [M05](docs/milestones/M05-closing-the-loop.md) | Closing the Loop | Deterministic simulation, counter-based RNG, FP determinism, test oracles | 2 wk |
| [M06](docs/milestones/M06-carrier-aggregation.md) | Carrier Aggregation | Shared-state design, plan/commit protocols, data-oriented thinking | 2 wk |
| [M07](docs/milestones/M07-concurrency.md) | Concurrency | Memory model, atomics, lock-free queues, `jthread`/`barrier`, deterministic parallelism | 3 wk |
| [M08](docs/milestones/M08-realtime-performance.md) | Real Time & Performance | Caches, SoA, vectorization, `perf`, latency methodology, RT Linux, binary logging | 2–3 wk |
| [M09](docs/milestones/M09-systems-io.md) | Systems I/O | `epoll`, UDP batching, Unix sockets, shared memory, seqlocks, signals | 2 wk |
| [M10](docs/milestones/M10-plugins-abi.md) | Plugins, Linking & ABI | ELF, `dlopen`, visibility, C ABI, PIMPL, ODR, safe reclamation | 2 wk |
| [M11](docs/milestones/M11-control-plane.md) | Control Plane & Exception Safety | Strong guarantee, transactions, RCU snapshots, fault injection | 2 wk |
| [M12](docs/milestones/M12-capstone.md) | Scale, Replay & Production Readiness | Scaling analysis, record/replay, soak testing, architecture docs, final review | 3 wk |

That's about **26–30 weeks** at 8–10 hours a week. It's meant to be hard. Each milestone has
required **gates** for a Pass and **stretch goals** for Distinction.

## Concept coverage

Every topic expected of an experienced C++ engineer is exercised in the project, not just read
about:

| Concept | Primary | Also | Drills |
|---|---|---|---|
| Language fundamentals (types, conversions, `constexpr`, value categories) | M01 | M03, M04 | 02, 03 |
| Pointers, references & lifetimes | M02, M03 | M04, M10 | 01, 08 |
| Memory management (pools, arenas, allocators, alignment) | M02 | M03, M08, M11 | 01, 09 |
| Smart pointers (`unique_ptr` deleters, `shared_ptr`, intrusive, `weak_ptr`) | M02, M11 | M10 | 08 |
| OOP (interfaces, NVI, LSP, composition) | M04 | M06, M10 | 06 |
| Move semantics & `noexcept` | M02 | M03, M04 | 09 |
| Templates & generic programming (concepts, CRTP, variadics, type erasure) | M01, M02, M08 | M07 | |
| Exception handling & safety guarantees | M03, M11 | M02 | 10 |
| STL (containers, algorithms, iterator invalidation, `pmr`) | M04 | M02, M03 | 01, 09 |
| Concurrency & multithreading (memory model, lock-free, reclamation) | M07, M09, M10 | M11 | 03, 04, 07 |
| Cache & performance engineering | M08 | M02, M04, M07 | 04, 09 |
| Compilation, linking, ABI, ODR | M00, M10 | M01 | 06, 08, 11 |
| Debugging tools (sanitizers, gdb, perf, valgrind, fuzzers) | M00, M03, M08 | all | all |
| Design patterns & idioms (RAII, PIMPL, Strategy, State, Command, type erasure, copy-and-swap) | M04 | M02, M10, M11 | 10 |
| Low-level systems programming (Linux I/O, shm, signals, ELF) | M09 | M03, M08, M10 | 08 |
| High-scale architecture (sharding, backpressure, observability, replay) | M12 | M06, M07, M09 | |
| Low-latency systems (deadlines, zero-alloc, jitter, RT scheduling) | M08 | M07, M09 | 04 |
| Testing (property, fuzz, golden, deterministic simulation, fault injection) | M03, M05 | M07, M11 | 05 |

## Debug drills

[`drills/`](drills/) contains 11 small programs from fictional LEAP incidents. Each is broken in a
realistic way: use-after-free behind a vector reallocation, SFN wraparound, a data race that
"works" at `-O0`, false sharing, a fuzzable parser, the static-init-order fiasco, lock-order
deadlock, `dlclose` lifetime, a non-`noexcept` move, broken exception safety, and an ODR violation
from mismatched build flags. You diagnose each with **tools** and write an RCA. All of them are
verified to reproduce with GCC 13 / Clang 18 on Linux.

## Rules of engagement

- **You write all project code.** The reviewer explains concepts freely, gives project hints only
  through the [hint ladder](docs/REVIEW.md#5-hint-ladder), and never writes solutions.
- **Honest reviews.** Reviewers follow the [rulebook](docs/REVIEWER_RULEBOOK.md): every finding is
  reproduced or argued step by step, scores are capped by the findings, and nothing is softened. If
  you ask for a relaxed verdict, both verdicts are recorded.
- **House rules** ([PROBLEM.md §6](docs/PROBLEM.md#6-engineering-constraints-house-rules)): C++20,
  no third-party libraries beyond test and benchmark frameworks, `-Werror`, sanitizers in CI from
  day one, no raw owning pointers, every non-`seq_cst` memory order justified, and *numbers or it
  didn't happen*.
- **Public specs only.** Build everything from public 3GPP specifications and your own
  understanding. Never bring employer code or internal documents into this repository.

## Repository layout

```
AGENTS.md             standing rules for AI agents in this repo (CLAUDE.md imports it)
docs/
  PROBLEM.md          the specification (story, domain model, FR/NFR, wire formats, trace rules)
  REVIEW.md           review protocol, rubric, verdicts, hint ladder
  REVIEWER_RULEBOOK.md  binding procedure for AI reviewers: verification, judging, recording
  PROGRESS.md         your scoreboard; update after each review
  milestones/         M00..M12, one file each
  templates/          milestone report and ADR templates
  reports/            your milestone reports (MNN.md)
  reviews/            the reviews of your work (MNN-rR.md, drill-NN-rR.md)
  adr/                your architecture decision records
configs/              load profiles (tiny, ci, reference, stress) and the config key reference
drills/               debugging drills with READMEs; your RCAs go next to them
                      (.answer-key.b64 is for reviewers; don't decode it before your RCA)
(your code)           CMakeLists.txt, include/, src/, tests/, bench/, fuzz/, tools/, plugins/ (from M00)
```

## Core bookshelf

Each milestone lists focused reading. These are the books worth owning:

- Scott Meyers, *Effective Modern C++*
- Anthony Williams, *C++ Concurrency in Action* (2nd ed.)
- Klaus Iglberger, *C++ Software Design*
- Vandevoorde, Josuttis & Gregor, *C++ Templates: The Complete Guide* (2nd ed.)
- Fedor Pikus, *The Art of Writing Efficient Programs*
- Michael Kerrisk, *The Linux Programming Interface*
- John Lakos, *Large-Scale C++, Volume I*
- Online: cppreference.com, the C++ Core Guidelines, Ulrich Drepper's "What Every Programmer
  Should Know About Memory" and "How To Write Shared Libraries".
