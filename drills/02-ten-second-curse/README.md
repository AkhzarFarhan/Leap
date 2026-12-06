# Drill 02: The Ten-Second Curse

**Incident.** A KPI dashboard shows a burst of "protocol errors" (HARQ feedback expected but not
available) and an absurd average HARQ round-trip time, at perfectly regular intervals. Nobody can
reproduce it in unit tests, which all run for a few hundred slots.

**Build & run**

```bash
cmake -S drills/02-ten-second-curse -B build/drills/02 && cmake --build build/drills/02 && ./build/drills/02/ten_second_curse
```

**Your mission**

1. Use **gdb only** (no printf debugging, no code edits) to stop the program at the exact moment
   the first protocol error is counted, and inspect the state that led to it. Record the gdb
   commands you used (conditional breakpoints, watchpoints, `display`, etc.) in your RCA.
2. There are two distinct symptoms. Find the root cause of each.
3. Fix it. Then answer: what representation of time would make this whole class of bug
   impossible inside the scheduler? Where does the conversion to/from on-air values belong?
4. Write a unit test that would have caught it in < 1 ms of runtime.

<details><summary>Tool hint (after 30 min)</summary>

`break <file>:<line> if <condition>` and `watch -l <expr>` are your friends. Pay attention to the
interval between bursts. What is special about it in NR?
</details>
