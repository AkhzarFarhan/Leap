# Drill 01: Retransmission Ghosts

**Incident.** A field cell crashes roughly once a day. The crash dumps are never in the same
function. Ops noticed that the crash is always within a few seconds of a UE attaching. In the lab,
the same build runs for days, and the retransmission log looks perfectly normal.

**Build & run**

```bash
cmake -S drills/01-retx-ghosts -B build/drills/01 && cmake --build build/drills/01 && ./build/drills/01/retx_ghosts
```

**Your mission**

1. Make the bug impossible to miss on your machine.
2. Explain why the lab build "works" and why the field crashes land in random places.
3. Fix it two ways: (a) minimal; (b) the way you'd design HARQ/UE storage for a real gNB where
   UEs attach and detach constantly. Compare the two on safety, performance and code clarity.
4. Add a regression test that fails before the fix *in a normal CI run*.

<details><summary>Tool hint (after 30 min)</summary>

The memory the retransmission queue points at may no longer belong to anyone. Which sanitizer
tracks the lifetime of heap memory?
</details>
