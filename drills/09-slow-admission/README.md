# Drill 09: Slow Admission

**Incident.** During a stadium event, mass UE admission caused latency spikes, and the process
allocated roughly twice the memory its capacity planning predicted. Every allocation is accounted
for and nothing leaks.

**Build & run**

```bash
cmake -S drills/09-slow-admission -B build/drills/09 && cmake --build build/drills/09 && ./build/drills/09/slow_admission
```

**Your mission**

1. Find where the extra memory comes from using a profiler (`perf record -g`, `heaptrack`, or
   `valgrind --tool=massif`), not by reading code. Attach the evidence.
2. Explain which standard library rule decides between copying and moving here, and why it exists
   (what guarantee would be broken otherwise?).
3. Fix it with a one-token change. Then add a `static_assert` that guarantees nobody can
   reintroduce the bug silently.
4. Even after the fix, why is `std::vector<UeContext>` the wrong container for UE contexts in a
   gNB? Propose the right storage and justify it with numbers (see also Drill 01).

<details><summary>Tool hint (after 30 min)</summary>

Look up `std::move_if_noexcept` and `std::is_nothrow_move_constructible`.
</details>
