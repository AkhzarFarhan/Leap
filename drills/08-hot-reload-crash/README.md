# Drill 08: Hot Reload Crash

**Incident.** LEAP supports swapping a cell's scheduling policy plugin at runtime. Switching from
PF to RR crashes the process. The developer insists the RAII wrappers are "textbook".

**Build & run**

```bash
cmake -S drills/08-hot-reload-crash -B build/drills/08 && cmake --build build/drills/08 && ./build/drills/08/leap_host
```

**Your mission**

1. Get the backtrace. Then explain the crash at the level of the **process address space**: what
   memory was the CPU executing or reading when it faulted, and why was it gone?
   (`info proc mappings`, `info symbol <addr>`, `LD_DEBUG=files` are useful.)
2. There are **two** lifetime defects. One crashes on hot reload; the other would crash at
   shutdown once you fix the first. Find both.
3. Fix both. State the rule about member declaration order and destruction order you relied on.
4. The host `delete`s an object that was `new`ed inside the plugin. Why is that fragile across a
   plugin boundary? Redesign the plugin ABI (C functions, versioning, create/destroy pair) so it is
   robust even if the plugin is built with a different compiler or standard library.
5. Bonus: why might this bug *disappear* if the plugin uses certain C++ features (search:
   `STB_GNU_UNIQUE`, `RTLD_NODELETE`)? Why is "it doesn't crash" not evidence of correctness?

<details><summary>Tool hint (after 30 min)</summary>

In what order do the steps of `PolicySlot::load` run, and what does `dlclose` do when the
reference count drops to zero?
</details>
