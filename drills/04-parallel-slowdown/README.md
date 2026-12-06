# Drill 04: More Threads, Less Throughput

**Incident.** The team moved each component carrier to its own worker thread. Each carrier does
exactly the same amount of work as before, on its own data, with no locks. The prototype got
dramatically *slower* as carriers were added.

**Build & run**

```bash
cmake -S drills/04-parallel-slowdown -B build/drills/04 && cmake --build build/drills/04 && ./build/drills/04/parallel_slowdown
```

**Your mission**

1. Explain the slowdown with **hardware counter evidence**, not intuition. Capture `perf stat`
   output (and `perf c2c` if your machine supports it) before and after the fix.
2. Fix it in a way that is portable across CPUs. What does the standard library offer for this,
   and what are the caveats of using it in a struct that crosses an ABI boundary?
3. The counters use `memory_order_relaxed`. Is that correct here? Would `seq_cst` change the
   scaling? Measure it.
4. Propose the design you'd actually ship for per-carrier KPIs read by a telemetry thread at 10 Hz.
   (Hint: does the hot path need atomic read-modify-write at all?)

<details><summary>Tool hint (after 30 min)</summary>

`perf stat -e cache-misses,cache-references,L1-dcache-load-misses ...` and think about the size of
`CarrierKpi` versus the size of a cache line.
</details>
