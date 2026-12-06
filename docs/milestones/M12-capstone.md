# M12: Scale, Replay & Production Readiness (Capstone)

**Effort:** ~3 weeks · **Prerequisites:** M11

## Goal

Prove the system at **16 cells and 4096 UEs**, make real-time incidents **reproducible
bit-for-bit**, survive a long chaos soak, document the system as you would for a team that
inherits it, and pass a final design review.

## Why it matters

The "big leap" is not knowing more features. It is being the engineer who can own a system end to
end: scale it, debug it in production, explain it, and defend every trade-off under questioning.

## Concepts you will exercise

Scalability analysis (Amdahl, the Universal Scalability Law, Little's law) · sharding and
partitioning · NUMA awareness · static vs dynamic load balancing · backpressure and overload
control · deterministic record/replay as a debugging method · chaos and soak testing · operational
readiness (runbooks) · architecture documentation (C4, ADRs) · blameless postmortems · physical
design and levelization of a large C++ codebase.

## Tasks

1. **Scale.** Run `stress.conf` (16 cells in 4 CA groups, 4096 UEs) in virtual and real time.
   Produce a thread-scaling curve (1..N threads) with analysis (fitting the USL is optional). If you
   have a multi-socket machine, add NUMA-aware placement; if not, document how you would do it.
2. **Record/replay (FR-12).** `leap-replay` reproduces a 10-minute real-time session's trace
   bit-for-bit. Then demonstrate the method: hide a rare bug behind a flag, catch it in real time,
   reproduce it deterministically in replay, fix it, and show the replay passes.
3. **Soak.** Run `reference.conf` in real time for 4 hours under chaos:
   - random control commands and policy swaps
   - UDP garbage
   - `leap-top` restarts
   - CPU contention (e.g. `stress-ng`)

   Expect no `E` records, no crash, flat RSS, and NFR-3 met (or graceful, reported degradation).
4. **UE migration between shards** (optional, big-ticket): move a UE context between worker
   threads at a slot boundary, *with in-flight HARQ*, for load balancing. This is an ownership
   transfer protocol that must stay deterministic.
5. **Documentation:**
   - `docs/ARCHITECTURE.md`: C4 context, container and component views, the threading model, the
     data-ownership table, and the slot timeline.
   - All ADRs.
   - `docs/PERFORMANCE.md` (final).
   - `docs/OPERATIONS.md`: a runbook for deploying, tuning, monitoring, and debugging with replay.
   - `docs/POSTMORTEM.md`: the hardest bug you hit in this project, in blameless format.
6. **Final design review.** 60–90 minutes of oral questions across the whole system. The reviewer
   will pick any line of code and ask "why?".

## Acceptance gates

- [ ] `stress.conf`: deterministic, verified and integrity-clean in virtual time, with a scaling
      report.
- [ ] A bit-exact replay demonstration.
- [ ] A 4-hour soak report.
- [ ] Documentation complete.
- [ ] Final review passed (see [REVIEW.md](../REVIEW.md#7-final-review)).

## Defend your design (sample of the final review)

1. If you started over, what are the three decisions you would change, and what did each one cost
   you?
2. Where is the next bottleneck at 64 cells? Show the evidence that predicts it.
3. A customer reports one cell freezing for 3 slots every few hours. Walk through how you'd find it
   with what you built.
4. Which invariant is the system's weakest guarantee today, and how would you strengthen it?
5. Explain your threading model to a new team member in 5 minutes, without notes.

## Stretch (Distinction)

- PDCCH CCE allocation with aggregation levels and search-space hashing (TS 38.213 §10.1),
  replacing `max_ues_per_slot` as the limiting resource.
- A multi-process architecture (one `leapd` per CA group, coordinated over shared memory), compared
  with the multi-threaded one.
- An ARM64 port of the hot path, with a performance comparison.

## Reading

- Neil Gunther on the Universal Scalability Law, and Little's law.
- Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 1, 6 and 8, for architectural
  thinking.
- Simon Brown, the C4 model (c4model.com), and Michael Nygard, "Documenting Architecture
  Decisions".
- Google, *Site Reliability Engineering*: the "Postmortem Culture" chapter.
- John Lakos, *Large-Scale C++, Volume I: Process and Architecture* (2019): physical design and
  levelization.
