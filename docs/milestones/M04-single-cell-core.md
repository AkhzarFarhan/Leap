# M04: The Single-Cell MAC Core

**Effort:** 2–3 weeks · **Prerequisites:** M01–M03

## Goal

Build the heart of LEAP for **one cell, single-threaded**: UE contexts, DL buffers, logical
channel prioritization, HARQ, link adaptation, scheduling policies and TB building, all unit
testable without the emulator.

## Why it matters

This is where design quality shows. The domain is familiar to you, so the challenge is entirely in
the engineering: clear ownership, an engine/policy boundary that can't be abused, state machines
that can't reach illegal states, and a hot path that is fast *by construction*.

## Concepts you will exercise

Interfaces done right (virtual destructors, NVI, `final`, slicing, Liskov) · composition over
inheritance · state machines (enum + `switch`, `std::variant` states, transition tables) · Strategy
and Factory/Registry · dependency injection for testability · const-correctness and interface
design · STL algorithms (`nth_element`, `partial_sort`, `stable_partition`) and ranges · iterator
and reference invalidation · container choice · concepts as an alternative to virtual interfaces ·
fakes vs mocks.

## Tasks

1. **`UeContext`** (in your M02 `SlotMap`): per-serving-cell state (HARQ entity, CQI and OLLA
   state), LC buffers (SDU queues backed by M02 pools), PF averages.
2. **HARQ** ([PROBLEM §3.6](../PROBLEM.md#36-harq)). The process state machine runs Idle →
   AwaitingFeedback → (ACK → Idle) | (NACK → PendingRetx → AwaitingFeedback ...) | (NACK at tx=4 →
   Idle, TB lost). Illegal transitions are unrepresentable or loudly asserted. Feedback for an
   idle or unknown process is a counted protocol error, not a crash.
3. **Link adaptation** ([§3.8](../PROBLEM.md#38-link-adaptation)): CQI ingestion, OLLA, MCS
   selection. Use pure functions where possible, tested against hand-computed cases.
4. **LCP and TB fill:** given a grant's TBS and the UE's buffers, produce the MAC PDU (M03
   encoder) and RLC-lite segments. The TB is **always** filled exactly, and the byte accounting is
   exact.
5. **Policy interface.** Decide what the engine shows a policy (a read-only candidate view:
   handle, buffered bytes, achievable rate, PF average, HARQ availability, ...) and what a policy
   returns (allocation decisions). Design it so that a policy *cannot* violate invariants or, if it
   tries, the engine detects it. Implement `rr`, `pf` and `maxci` in-process. Plugins come in M10,
   but **design for a C ABI now**: no STL types or ownership across the boundary.
6. **Cell scheduler, per slot:** retransmissions → SRB data → policy for new data → contiguous PRB
   allocation → HARQ/LA updates → TB building. The output is the slot's grants and TBs for the PHY.
7. **Scenario tests with a fake PHY** that you drive manually:
   - One full-buffer UE produces the exact expected TBS sequence.
   - A NACK produces a retransmission at exactly the right slot with the same TBS.
   - Four NACKs lose the TB.
   - All 16 processes busy (large K1) causes a HARQ stall.
   - RR is exactly fair.
   - PF with two UEs at different SINRs converges to equal *time* share (check against theory).

## Acceptance gates

- [ ] ≥ 80% line coverage of the core. All scenario tests pass.
- [ ] An engine-side validator checks every invariant (no PRB overlap, at most one grant per UE,
      `max_ues_per_slot`, exact TB fill) in debug builds. A deliberately broken test policy
      (overlapping PRBs, a UE twice, too many UEs) is **rejected** without corrupting state.
- [ ] `run_slot()` allocates nothing after warm-up (`ScopedAllocationGuard`).
- [ ] Benchmark: `run_slot()` with 1000 full-buffer UEs, 273 PRBs and 16 grants per slot, in
      ns/slot. Profile it (`perf record`) and explain the top 3 hotspots.

## Traps the reviewer will probe

- Holding a reference or iterator to a UE across a call that can erase or insert.
- Sorting all 1000 UEs to pick 16. And sort *instability* with equal metrics as a source of
  nondeterminism (tie-break by RNTI or handle, deliberately).
- PF with `R_avg = 0` (new UE): division by zero, `inf`, `NaN` comparisons.
- Updating `R_avg` for every UE every slot (O(N)) when only scheduled UEs changed. There is a
  closed form for lazy decay.
- A policy interface that returns a `std::vector` by value, which allocates every slot.
- A virtual call per UE per slot, when a call per slot would do.
- Polymorphic base classes with public non-virtual destructors. When should an interface's
  destructor be `protected`?

## Defend your design

1. Show your class/ownership diagram. Who owns what? Where does the policy/engine boundary sit,
   and why there?
2. HARQ state machine: enum + `switch`, `variant`, or table? How are illegal transitions prevented?
3. How does a policy say "UE X gets N PRBs" without being able to break an invariant?
4. How is PF deterministic in the presence of ties and floating-point rounding?
5. Why is your policy interface's call granularity right for performance?

## Stretch (Distinction)

- Type 0 (RBG bitmap) allocation, selectable per cell.
- Frequency-selective scheduling: add per-subband SINR offsets to the channel model and allocate on
  the best subbands.
- A delay-aware policy for the low-rate CBR flows (M-LWDF or EXP/PF), with a latency comparison.

## Reading

- Klaus Iglberger, *C++ Software Design* (2022): Strategy, Visitor, Type Erasure, and design for
  change. The best modern treatment of classic patterns.
- Herb Sutter, "Virtuality" (C/C++ Users Journal, 2001): the NVI idiom.
- Sean Parent, "Inheritance Is the Base Class of Evil" (GoingNative 2013).
- F. Capozzi et al., "Downlink Packet Scheduling in LTE Cellular Networks: Key Design Issues and a
  Survey", IEEE Communications Surveys & Tutorials, 2013.
