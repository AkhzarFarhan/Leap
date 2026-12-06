# M01: Vocabulary Types & Compile-Time Tables

**Effort:** 1.5–2 weeks · **Prerequisites:** M00 · **Drills first:** [02](../../drills/02-ten-second-curse/)

## Goal

Make illegal states unrepresentable. Build LEAP's vocabulary (IDs, quantities, time, PRB ranges)
so that misuse is a **compile error**, and build the 3GPP tables (MCS, TBS, RIV) so that their
correctness is **checked at compile time**.

## Why it matters

The scheduler is a mass of integers: RNTIs, cell IDs, HARQ IDs, PRBs, bytes, bits, slots. Mixing
them up compiles silently in C and C-style C++, and many field bugs are exactly that. Wraparound
bugs (Drill 02) have taken down real networks. Strong types are free at runtime, and they are the
cheapest bug prevention there is.

## Concepts you will exercise

Strong typedefs with phantom tag templates · operator overloading rules and hidden friends ·
`explicit` (constructors and conversion operators) · `constexpr` / `consteval` / `constinit` ·
`static_assert` · `operator<=>` and defaulted comparisons, and when *not* to default them · integer
promotion and the usual arithmetic conversions · signed/unsigned pitfalls · modular (serial number)
arithmetic · `enum class` with fixed underlying types · `[[nodiscard]]` · concepts as constraints ·
`std::hash` specialization · exact rational arithmetic · compile-fail testing.

## Tasks

1. **Strong types.** Write `StrongId<Tag, Rep>` (comparable and hashable, no arithmetic) and
   `Quantity<Tag, Rep>` (`+`/`−` with the same type, scaling by a scalar, explicit conversions).
   Define at least: `Rnti`, `CellId`, `HarqId`, `Lcid`, `ScellIndex`, `Bytes`, `Bits`, `PrbCount`,
   `Layers`, `Mcs`. `Bits` ↔ `Bytes` conversion must be explicit and state its rounding policy.
2. **Zero overhead.** Prove it with `static_assert(sizeof(...))`, `std::is_trivially_copyable`,
   and an assembly comparison (Compiler Explorer or `objdump`) of a loop over raw `uint16_t` vs
   over `Rnti`.
3. **Time.** Write `AbsSlot` (64-bit, monotonic), `SlotDelta`, and `SlotPoint` (SFN/slot, wraps at
   20480). Allow only meaningful operations: `AbsSlot ± SlotDelta`, `AbsSlot − AbsSlot`,
   `AbsSlot → SlotPoint`, and `SlotPoint` distance within a half window. `SlotPoint + SlotPoint`
   must not compile. Decide whether `SlotPoint` has ordering at all, and defend the decision.
4. **PRB ranges and RIV.** Write `PrbRange{start, len}` with its invariants, and `constexpr`
   `riv_encode` / `riv_decode` for a BWP size N. Round-trip exhaustively for N ∈ {24, 51, 106,
   273}, and do it at compile time for at least one N.
5. **MCS and TBS.** Put MCS table 2 and the 93-entry TBS table in `constexpr` data. Write
   `constexpr Bits tbs(Mcs, PrbCount, Layers)` exactly per TS 38.214 §5.1.3.2. Code rates 682.5 and
   916.5 must be represented **exactly**: no floating point in TBS computation. Check every golden
   value in [PROBLEM.md A.5](../PROBLEM.md#a5-tbs-golden-values-n_symb12-n_dmrs12-n_oh0-mcs-table-2)
   with `static_assert` *and* in a unit test.
6. **Precomputed TBS table.** Generate a full `tbs[layers][mcs][prbs]` table at compile time.
   Measure the compile-time cost, then benchmark table lookup against computation. A 61 KB table
   is not free in L1/L2, so justify your choice for the hot path.
7. **Compile-fail tests.** Build a CMake mechanism that proves illegal code does not compile, and
   checks that the error message contains an expected substring (so a typo doesn't pass as a
   "failure"). Write at least 8 cases, e.g. `Rnti + Rnti`, `SlotPoint + SlotPoint`,
   `Bytes b = Bits{8}`, and `Rnti r = 5`.
8. **Formatting.** Make every vocabulary type printable (`std::formatter` specializations, or your
   own `to_chars`-based scheme).

## Acceptance gates

- [ ] All TBS and RIV golden values pass, with exhaustive RIV round trips for 4 BWP sizes.
- [ ] ≥ 8 compile-fail tests pass for the *right* reason.
- [ ] Zero-overhead evidence (sizes, traits, assembly) is in the report.
- [ ] `SlotPoint` tests cross ≥ 3 wraps. Property test: for random `a` and `d` in
      [−10239, 10239], `distance(a, a + d) == d`.
- [ ] No `-Wconversion` suppressions anywhere. `leap::narrow` is used where narrowing is intended.
- [ ] Drill 02 RCA committed.

## Traps the reviewer will probe

- `uint16_t + uint16_t` is `int`. `uint32_t a − b` silently wraps.
- Non-`explicit` single-argument constructors and `operator bool`.
- Defaulting `<=>` on a type with no total order. What does "less than" mean on a circle?
- A `constexpr` function you *think* runs at compile time but doesn't. When is it guaranteed?
- `static constexpr` vs `inline constexpr` at namespace scope in headers: linkage and ODR.
- Hashing strong types for `std::unordered_map` without leaking the underlying type everywhere.

## Defend your design

1. Does `SlotPoint` have `operator<`? If yes, what exactly does it mean, and what breaks when two
   points are more than 10240 slots apart? If no, how does code compare times?
2. Draw the boundary: where in the system does `SlotPoint` appear, and where `AbsSlot`? Why?
3. TBS table or computation on the hot path: show the numbers (latency *and* cache footprint).
4. What would allowing `Rnti` → `uint16_t` implicit conversion cost you? Give a concrete bug.
5. How are 682.5 and 916.5 represented, and how do you know `N_info` is computed exactly?

## Stretch (Distinction)

- Dimensional analysis: `Bytes / Duration → BitRate` checked at compile time (a mini mp-units).
- Type 0 RBG masks (`PrbMask` over 275 bits), with conversion to and from `PrbRange` sets.
- A `consteval` format-string checker for your own logging macro (reused in M08).

## Reading

- Jonathan Müller, blog series on strong typedefs (foonathan.net) and the `type_safe` library docs.
- *C++ Templates: The Complete Guide* (2nd ed.), Vandevoorde, Josuttis & Gregor, ch. 1–5.
- cppreference: *Implicit conversions*, *Arithmetic operators* (promotions), *Default comparisons*,
  *constexpr specifier*, *consteval*, *constinit*.
- RFC 1982, *Serial Number Arithmetic*. The same problem, solved in 1996.
- TS 38.214 §5.1.2.2 (resource allocation) and §5.1.3 (MCS and TBS).
