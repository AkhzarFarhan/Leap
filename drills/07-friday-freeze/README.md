# Drill 07: The Friday Freeze

**Incident.** A cell occasionally stops scheduling during maintenance windows, when O&M pushes
configuration changes. The process is alive, uses 0% CPU, and never recovers. It happened twice in
a month; nobody can reproduce it. The soak test (`--stress`) does reproduce it, but nobody has
looked at why.

**Build & run**

```bash
cmake -S drills/07-friday-freeze -B build/drills/07 && cmake --build build/drills/07
./build/drills/07/friday_freeze              # normal: almost always completes
timeout 5 ./build/drills/07/friday_freeze --stress; echo "exit=$?"
```

**Your mission**

1. While it is frozen, attach gdb to the live process and capture all thread backtraces. Name the
   exact condition from the evidence.
2. Find a tool that reports this defect from a run that **does not** freeze (the normal mode).
   Note: the instrumented binary may itself freeze after reporting. Why?
3. Fix it in two ways: (a) a lock-ordering discipline (and how you'd enforce it in a large
   codebase), and (b) a redesign where the slot worker takes no lock that O&M can hold. Which one
   belongs in a real-time scheduler, and why?
4. What does `std::scoped_lock` with two mutexes do, and why is it not the whole answer here?

<details><summary>Tool hint (after 30 min)</summary>

`gdb -p <pid> -batch -ex "thread apply all bt"`. ThreadSanitizer has a deadlock detector:
"lock-order-inversion".
</details>
