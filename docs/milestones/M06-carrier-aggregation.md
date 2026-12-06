# M06: Carrier Aggregation

**Effort:** ~2 weeks · **Prerequisites:** M05

## Goal

Multiple cells, CA UEs, the SCell lifecycle, and the **cross-carrier buffer problem**. It stays
single-threaded, but is explicitly designed so that M07 can parallelize it without a rewrite.

## Why it matters

This is your home turf, and it is also the place where concurrency will bite hardest. A CA UE has
one buffer and up to four schedulers competing for it in the same slot. Getting the *data flow*
right on one thread, with every read and write written down, is what makes the parallel version
possible.

## Concepts you will exercise

Explicit shared-state design (ownership and read/write sets) · two-phase (plan/commit) protocols
· invariants that span aggregates · data-oriented thinking (what does each cell *actually* need?)
· event types as `std::variant` · Observer vs direct calls · timeline-based testing of state
machines.

## Tasks

1. **Multi-cell** configs (`ci.conf`), CA groups, and per-serving-cell HARQ and link adaptation.
2. **SCell lifecycle** ([PROBLEM §3.12](../PROBLEM.md#312-carrier-aggregation-procedures)), on
   both sides:
   - gNB side: activation CE → ACK at `f` → schedulable from `f + 6`; a failed CE is retried;
     deactivation drops pending retransmissions.
   - UE side, in the emulator: apply the CE when its TB is decoded.
3. **Cross-carrier byte budgeting.** Implement **at least two** strategies, selectable by config:
   - **Sequential:** cells are scheduled in a fixed order, and each sees what the previous ones
     left.
   - **Plan/commit:** a per-slot CA pre-pass splits each CA UE's buffer across its active cells
     (by expected rate, or a rule you justify). Cells schedule independently within their budgets,
     then a commit phase reconciles unused budget.

   Compare throughput, fairness, CA padding waste and CPU time.
4. **CA-aware PF:** use aggregate `R_avg` across serving cells.
5. **Tests:**
   - Exact activation timelines (golden trace snippets).
   - A lost activation CE is retried.
   - Deactivation in the middle of a retransmission.
   - A lone 4-cell full-buffer UE gets about the sum of the capacities.
   - **Property test:** random configs and seeds, then `leap-verify` + integrity + the
     no-over-allocation invariant.

## Acceptance gates

- [ ] `ci.conf`, 50 000 slots: `leap-verify` passes (including C4 and C9), no `E` records, the
      hash is deterministic.
- [ ] A strategy comparison table is in the report.
- [ ] **Read/write-set table (ADR):** for every phase of a slot, which component reads and writes
      which data. This table is the input to M07, so make it precise.

## Traps the reviewer will probe

- Cell A reads the UE buffer size, cell B takes bytes, then A builds its TB from the stale size:
  overflow or under-fill.
- A MAC CE consumes TB bytes (subheader + payload), and the budget must include it.
- Activation timing anchored on the *feedback* slot of the TB carrying the CE, not its tx slot.
  And on the slot of its *last* retransmission's feedback.
- UE removal and SCell deactivation in the same slot. What is the event order?
- CA-aware PF for a brand-new UE (no history).

## Defend your design

1. Draw your slot-phase diagram. What is read and written by whom, in each phase?
2. Why CA-aware PF? Show the fairness numbers with and without it.
3. Which budgeting strategy will you parallelize in M07, and why that one?

## Stretch (Distinction)

- Cross-carrier scheduling: the PCell PDCCH schedules SCell PDSCH, so PDCCH capacity on the PCell
  is shared.
- Load-aware SCell activation (prefer the least-loaded SCells).
- A GBR-aware CA split (per-UE throughput targets).

## Reading

- TS 38.321 §5.9 (Activation/Deactivation of SCells).
- Y. Wang, K. I. Pedersen et al., "Carrier Load Balancing and Packet Scheduling for Multi-Carrier
  Systems", IEEE Trans. Wireless Communications, 2010.
- Mike Acton, "Data-Oriented Design and C++" (CppCon 2014).
