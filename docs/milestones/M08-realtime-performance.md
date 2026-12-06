# M08: Real Time & Performance Engineering

**Effort:** 2–3 weeks · **Prerequisites:** M07 · **Drills first:** [04](../../drills/04-parallel-slowdown/)

## Goal

Meet NFR-2 (virtual-time throughput) and **NFR-3 (p99.99 ≤ 250 µs)** with evidence. Replace every
performance guess with a measurement, and keep the system consistent when a deadline is missed.

## Why it matters

Low-latency engineering is a discipline of measurement. Interviewers at HFT firms, network
equipment vendors and game studios probe exactly this: do you know *why* code is fast or slow at
the hardware level, and can you prove it?

## Concepts you will exercise

Caches (lines, associativity, prefetchers) · TLB and huge pages · branch prediction ·
auto-vectorization and SIMD · AoS vs SoA · bandwidth vs latency · clocks (`steady_clock`,
`CLOCK_MONOTONIC`, TSC) · `timerfd` vs busy-spin · Linux scheduling (CFS, `SCHED_FIFO`, RT
throttling, `isolcpus`, `nohz_full`, IRQ affinity) · page faults (`mlockall`, pre-faulting) ·
latency measurement methodology (coordinated omission) · HDR histograms · the cost of polymorphism
(virtual, CRTP, `variant`/`visit`, templates, `std::function`) · inlining, LTO and PGO · `perf`
(`stat`, `record`, `report`, `annotate`, `c2c`) · flame graphs · binary logging with deferred
formatting.

## Tasks

1. **Real-time slot clock:** a `timerfd` variant and a busy-spin variant. Measure tick jitter
   (histogram) for both, then choose and justify.
2. **Deadline handling.** Scheduling a slot must finish within `slot_budget_us`. On overrun, the
   slot is `LATE` (`L` record) and nothing is transmitted, and **HARQ, link adaptation and buffer
   state must be consistent with "nothing was transmitted"**: two-phase commit or rollback, your
   choice. Add overload control that sheds work (e.g. the candidate list size) as the deadline
   approaches.
3. **Latency histogram:** fixed memory, single-writer and lock-free, log-linear buckets, mergeable.
   Keep one per cell, covering p50 through max.
4. **Low-latency logger:** the hot path writes a fixed-size binary record (format-string pointer
   plus serialized arguments) into a per-thread SPSC ring, and a background thread formats and
   writes. Use variadic templates and compile-time format checking. It never allocates or blocks,
   and drops (counted) when full. Remove `{fmt}`/iostream logging from all non-test code.
5. **Profile-driven optimization** of the slot path on `reference.conf`. Start from a flame graph
   and apply **at least 4 optimizations**, each with before/after numbers. Candidates: SoA for PF
   candidate data, TBS table lookups, top-K selection, a branchless and vectorized metric loop
   (verify with `-fopt-info-vec` / `-Rpass=loop-vectorize`), prefetching, hoisting virtual
   dispatch out of per-UE loops, huge pages for pools, and thread pinning.
6. **Polymorphism benchmark:** the same PF metric loop through a virtual call per UE, a virtual
   call per batch, CRTP, `std::variant`+`std::visit`, `std::function`, and a template parameter.
   Explain the results with counters (instructions, IPC, branch-misses).
7. **System tuning, measured:** affinity (`pthread_setaffinity_np`), `SCHED_FIFO` (with a safety
   note on RT throttling), `mlockall`, pool pre-faulting, THP on/off. Measure each effect.
8. **`docs/PERFORMANCE.md`:** methodology, machine description, and every number with its
   reproduction command.

## Acceptance gates

- [ ] NFR-2 and NFR-3 met. Alternatively, for a *Conditional Pass*, a rigorous, evidence-backed
      analysis of the remaining gap and a plan.
- [ ] NFR-4: zero slot-path allocations over a full `reference.conf` run (tracker build).
- [ ] No syscalls from slot workers in steady state, other than the clock wait if you use
      `timerfd` (`strace -f -c` or `perf trace`).
- [ ] An optimization table with ≥ 4 reproducible entries.
- [ ] LATE test: inject an overrun. Expect an `L` record and no `D` for that slot, `leap-verify`
      still passes, and the integrity oracle is clean.
- [ ] Drill 04 RCA committed.

## Traps the reviewer will probe

- Calling `steady_clock::now()` per UE, so the measurement becomes the workload.
- Coordinated omission: a latency number that hides the stalls.
- Microbenchmarks with warm caches, when the real slot path runs with cold caches every 500 µs.
  `DoNotOptimize`/`ClobberMemory` misuse.
- Frequency scaling and turbo noise. Report the variance, not just the best run.
- A logger that captures a `std::string_view` or `const char*` to a temporary.
- `SCHED_FIFO` + busy-spin on a core shared with kernel threads: a frozen machine.
- `-ffast-math` to get vectorization. It breaks your M05 determinism contract.

## Defend your design

1. Show the flame graphs, before and after. What was the biggest win, and why did it work at the
   hardware level?
2. Is your p99.99 trustworthy? Methodology, sample count, warm-up, coordinated omission.
3. `timerfd` or spin: what do you pay in CPU, and what do you get in jitter?
4. A slot goes LATE. Walk through every piece of state and show it is consistent.
5. Where was virtual dispatch *not* the bottleneck you expected, and why?

## Stretch (Distinction)

- PGO and LTO, measured.
- Isolated cores with `nohz_full` and IRQ affinity: **max ≤ 250 µs over 10 minutes**.
- Explicit SIMD (intrinsics with runtime dispatch, or `std::experimental::simd`) against
  auto-vectorization.
- Cache-miss attribution for the candidate-gathering phase (`perf mem` or cachegrind).

## Reading

- Ulrich Drepper, "What Every Programmer Should Know About Memory" (2007).
- Fedor Pikus, *The Art of Writing Efficient Programs* (2021).
- Carl Cook, "When a Microsecond Is an Eternity: High Performance Trading Systems in C++"
  (CppCon 2017).
- Chandler Carruth, "Efficiency with Algorithms, Performance with Data Structures" (CppCon 2014)
  and "Tuning C++: Benchmarks, and CPUs, and Compilers! Oh My!" (CppCon 2015).
- Gil Tene, "How NOT to Measure Latency".
- Brendan Gregg, *Systems Performance* (2nd ed.), and the flame graph material on
  brendangregg.com.
- Agner Fog, optimization manuals (agner.org/optimize).
