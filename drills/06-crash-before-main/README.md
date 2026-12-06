# Drill 06: Crash Before `main()`

**Incident.** The lab build works. The field build, produced by a different build script from the
*same sources*, segfaults immediately on startup. The core dump shows no `main()` frame at all.
(On another toolchain, the field build instead started but refused to run the cell: "unknown
scheduler policy".)

**Build & run**

```bash
cmake -S drills/06-crash-before-main -B build/drills/06 && cmake --build build/drills/06
./build/drills/06/leap_sched_lab
./build/drills/06/leap_sched_field
```

**Your mission**

1. Get a backtrace of the field crash in gdb and explain why there is no `main` frame.
2. Name the problem precisely, and find a sanitizer option that reports it explicitly even when
   the program happens not to crash.
3. Explain why the lab build "works". Is it guaranteed to keep working? What decides the order?
4. Fix it with (a) the classic idiom, and (b) a C++20 keyword that turns this class of bug into a
   compile error. Which globals in a codebase should get that keyword?
5. Why does `std::vector` as the registry type "magically" not have this problem, but `std::map` does?

<details><summary>Tool hint (after 30 min)</summary>

`ASAN_OPTIONS=check_initialization_order=1:strict_init_order=1`. Look up "static initialization
order fiasco" and `constinit`.
</details>
