# Drill 11: Flag Day

**Incident.** The stats team enabled Carrier Aggregation support in their library ahead of the
app team. Since then the app aborts with `*** stack smashing detected ***`. AddressSanitizer
points at a three-line function in the stats library that is obviously correct.

**Build & run**

```bash
cmake -S drills/11-flag-day -B build/drills/11 && cmake --build build/drills/11 && ./build/drills/11/flag_day
```

**Your mission**

1. Reproduce with ASan, and explain why the reported line is a *victim*, not the culprit.
2. Name the rule of the language that is violated. Then find the **compiler/linker diagnostic**
   that reports the root cause directly at build time.
3. Explain `PRIVATE` / `PUBLIC` / `INTERFACE` for `target_compile_definitions`, and why changing
   the keyword is only a partial fix.
4. Propose how a large codebase should handle feature flags that change type layout. Consider:
   configuration headers generated at build time, ABI tags / inline namespaces, `static_assert` on
   `sizeof`, and avoiding layout-changing macros entirely.
5. Bonus: show the layouts of both definitions with `pahole` or `-fdump-lang-class` /
   `clang -Xclang -fdump-record-layouts`.

<details><summary>Tool hint (after 30 min)</summary>

Build everything with `-flto -Wodr` (GCC). Compare `sizeof(leap::UeStats)` as seen by each
translation unit.
</details>
