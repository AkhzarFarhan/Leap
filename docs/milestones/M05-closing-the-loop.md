# M05: Closing the Loop: Emulator, Virtual Time, Trace & Verifier

**Effort:** ~2 weeks · **Prerequisites:** M04

## Goal

A complete single-cell system in virtual time: traffic in, PHY/UE emulation out, a deterministic
canonical trace, an **independent** conformance verifier, and KPIs. From here on, every change is
validated end to end, automatically.

## Why it matters

Deterministic simulation is how the most reliable systems are built (FoundationDB, TigerBeetle,
and every serious L1/L2 regression farm). A bug you can replay is a bug you can fix. And a test
oracle that is independent of the code under test catches what unit tests never will.

## Concepts you will exercise

Deterministic simulation · counter-based RNG · floating-point determinism (evaluation order,
reductions, `-ffp-contract`, `-ffast-math`, libm differences) · fast text output (`std::to_chars`,
buffering, no `std::endl`) · test oracles and golden files · statistical testing · dependency
inversion (the engine must not know whether the PHY is emulated) · separating mechanism from
policy.

## Tasks

1. **Counter-based RNG:** a pure function `(seed, key...) → uint64`, plus uniform and Gaussian
   helpers. Add statistical sanity tests (mean and variance over 10⁶ samples, chi-square over
   buckets).
2. **PHY and UE emulator** ([PROBLEM §3.7](../PROBLEM.md#37-channel-model-emulated-phy), FR-4):
   - Fading, decoding outcome, and HARQ-ACK at `n+K1`, plus CQI reports.
   - Parse every TB (M03), reassemble (M03), and verify SDU integrity.
   - Apply MAC CEs to UE-side state (you'll need it in M06).
3. **Built-in traffic generator** for virtual time ([§3.14](../PROBLEM.md#314-traffic)).
4. **`leapd --virtual-time --slots N --config F --trace T`** for single-cell configs.
5. **Trace writer** ([§8](../PROBLEM.md#8-trace-format-v1-and-conformance-rules)): canonical
   order, ≥ 1M records/s (benchmark it).
6. **`leap-verify`:** an independent implementation of rules C1–C11. It may share **only** the TBS
   computation with `leapd`, and you must argue even that. Every rule gets a unit test with a
   hand-written *violating* trace.
7. **KPIs:** the cell and UE KPIs of [Appendix E](../PROBLEM.md#appendix-e-kpis-minimum-set),
   printed as a report at exit.
8. **Golden end-to-end test:** `tiny.conf` for 50 000 slots (more than 2 SFN wraps). Check the
   trace SHA-256 is stable, `leap-verify` passes, there are no `E` records, and first-tx BLER is
   within 10% ± 2%.

## Acceptance gates

- [ ] The golden end-to-end test is in CI and passes under the `asan` preset too.
- [ ] Every conformance rule has a failing-trace test.
- [ ] **The oracle is demonstrably sharp.** A test injects a single bit flip into a TB payload,
      another reuses a buffer while it is still referenced, and both are caught (an `E` record or a
      failed check).
- [ ] Your determinism contract (which flags, which binary) is written down. Does your trace
      differ between your `debug` and `release` presets? If so, explain exactly why.

## Traps the reviewer will probe

- `std::normal_distribution` and friends: not specified across standard libraries, and stateful
  (libstdc++ caches a second value). That is why you build your own.
- FMA contraction: `-ffp-contract` defaults differ between GCC with a GNU dialect (which CMake
  picks by default via `CMAKE_CXX_EXTENSIONS`) and Clang. It only bites when FMA instructions are
  enabled (e.g. `-march=native`).
- KPI sums computed in different orders give different floating-point results.
- A verifier that calls the scheduler's own helpers shares the scheduler's bugs.
- Trace output through `std::ostream` with `std::endl` per line.

## Defend your design

1. List every source of nondeterminism you eliminated, and how.
2. How independent is your verifier really? What do they share, and why is that acceptable?
3. How do you know the integrity oracle would catch a *real* buffer bug? (Think mutation testing.)
4. Which compiler flags are part of the determinism contract, and how is that enforced?

## Stretch (Distinction)

- Mutation testing: manual or tool-driven mutants (flip comparisons, off-by-one), with your test
  suite's mutation score.
- A statistical KPI regression test: seeds 1..20, confidence intervals, and a check that a change
  doesn't shift KPIs beyond noise.
- Python plots comparing `rr` / `pf` / `maxci` throughput and fairness as load varies. Do they
  match theory?

## Reading

- Will Wilson, "Testing Distributed Systems w/ Deterministic Simulation" (Strange Loop 2014).
- TigerBeetle blog posts on VOPR and deterministic simulation testing.
- J. Salmon et al., "Parallel Random Numbers: As Easy as 1, 2, 3" (SC '11): Philox and Threefry.
- Bruce Dawson's floating-point series (randomascii.wordpress.com), especially the determinism
  posts.
