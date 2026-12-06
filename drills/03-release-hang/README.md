# Drill 03: Works in Debug, Hangs in Release

**Incident.** A developer's Debug build shuts down cleanly and prints sensible statistics. The CI
Release build either hangs at shutdown forever, or prints that zero slots were processed, depending
on which compiler built it. "Must be a compiler bug," says the developer.

**Build & run**

```bash
cmake -S drills/03-release-hang -B build/drills/03 && cmake --build build/drills/03
timeout 5 ./build/drills/03/release_hang; echo "exit=$?"
```

Also build it with `-DCMAKE_BUILD_TYPE=Debug`, and with both GCC and Clang.

**Your mission**

1. Prove it is not a compiler bug. Find the tool that reports the defect regardless of
   optimization level, and quote its report.
2. Look at the generated assembly for the worker loop at `-O0` and `-O2` (`objdump -d -C` or
   Compiler Explorer). Explain precisely what the optimizer did and why the C++ standard allows it.
3. Fix it. Justify every `std::memory_order` you choose. Is `volatile` a valid fix? Why not?
4. For the statistics counters: is "eventually consistent" acceptable for KPIs? What is the
   cheapest correct design for a counter written by one thread and read by another?

<details><summary>Tool hint (after 30 min)</summary>

Which sanitizer reasons about happens-before? Note: an instrumented build may itself hang if built
with optimization. Think about why.
</details>
