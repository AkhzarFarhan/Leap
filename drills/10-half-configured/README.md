# Drill 10: Half-Configured

**Incident.** O&M sends UE reconfigurations. Invalid ones are rejected with a clear error, and
O&M's contract says a rejected reconfiguration leaves the UE untouched. After a few rejections,
the scheduler starts seeing UEs with impossible configurations, and the memory footprint creeps up.

**Build & run**

```bash
cmake -S drills/10-half-configured -B build/drills/10 && cmake --build build/drills/10 && ./build/drills/10/half_configured
```

**Your mission**

1. Show the contract violation from the program output, and the leak with a tool.
2. Name the exception-safety guarantee that O&M's contract requires, and the one the code
   actually provides (be precise: none / basic / strong / nothrow).
3. There are more defects than the two visible ones: find at least one that only triggers if an
   allocation fails, and one that triggers if someone copies a `UeContext`. Prove each with a test.
4. Rewrite `reconfigure` to give the strong guarantee with **no raw `new`/`delete`** in the class.
5. Write a **fault-injection test**: make the N-th allocation throw `std::bad_alloc` for
   N = 1, 2, 3, ... until reconfiguration succeeds, and assert after each failure that the UE is
   bit-for-bit unchanged and nothing leaked. (Replacing global `operator new` in the test binary
   is a legitimate technique; explain the rules for doing so.)

<details><summary>Tool hint (after 30 min)</summary>

LeakSanitizer comes with ASan. For the design, look up "copy-and-swap" and "commit-or-rollback".
</details>
