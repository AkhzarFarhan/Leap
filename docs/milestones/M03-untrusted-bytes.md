# M03: Untrusted Bytes: Codecs, Parsers & Error Strategy

**Effort:** ~2 weeks · **Prerequisites:** M02 · **Drills first:** [05](../../drills/05-fuzz-me/)

## Goal

Encode and decode every byte LEAP exchanges (MAC PDUs, RLC-lite segments, SDU payloads, UDP
datagrams), and parse its config file, such that **no input can trigger undefined behavior**. Then
prove it with fuzzers. Along the way, establish the project's error-handling strategy.

## Why it matters

Parsers are where memory-safety vulnerabilities live. In a base station, malformed input from a
buggy peer must never take down a cell. Error handling is also a design decision that shapes every
API. Mixing strategies at random is a hallmark of junior code.

## Concepts you will exercise

`std::span`, `std::byte`, `std::string_view` and its lifetime traps · endianness · `memcpy` and
`std::bit_cast` as the legal type-puns · alignment and strict aliasing · bit manipulation ·
integer overflow in size arithmetic · `std::expected` · `std::error_code` / `error_category` ·
exceptions with context (`std::throw_with_nested`) · recursive-descent parsing · `std::variant` and
`std::visit` · `std::from_chars` · fuzzing (libFuzzer, corpora, dictionaries, round-trip fuzzing) ·
property-based testing · CRC-32C (table-driven, plus SSE4.2 with runtime CPU dispatch).

## Tasks

1. **`ByteReader`/`ByteWriter`** and **`BitReader`/`BitWriter`** over `std::span<std::byte>`.
   Every read is bounds-checked and returns an `expected`. Writes cannot exceed capacity.
2. **MAC PDU encoder** ([PROBLEM §3.11](../PROBLEM.md#311-mac-pdu-dl-sch)). It writes CEs, SDUs
   (choosing the 8-bit or 16-bit L form) and padding, and fills `TBS/8` bytes *exactly*. Even when
   the caller's budget math is wrong, it never writes out of bounds: it returns an error instead.
3. **MAC PDU decoder.** It is zero-copy (subPDUs are views into the TB) and returns structured
   errors (which subPDU, which offset, why).
4. **RLC-lite** ([§3.5](../PROBLEM.md#35-rlc-lite-segmentation)). The *segmenter* takes SDU
   queues and a byte budget and produces segments whose header sizes are accounted for exactly.
   The *reassembler* (UE side) handles SO, the last-segment flag, duplicates, overlaps and timeouts.
5. **CRC-32C.** Write a portable table-driven version and a hardware version (`_mm_crc32_u64`),
   selected at runtime. Test both against the check value `CRC32C("123456789") == 0xE3069283` and
   against each other on random data, and benchmark both in GB/s.
6. **SDU payload** generator and verifier ([§3.14](../PROBLEM.md#314-traffic)).
7. **UDP datagram parser** ([Appendix B.1](../PROBLEM.md#b1-udp-traffic-datagram-leap-trafficgen--leapd))
   producing validated SDU views.
8. **LEAP-conf.** Write the lexer, then a recursive-descent parser to an AST (`std::variant`
   values carrying source locations), then a validation layer, then a typed `GnbConfig`
   ([Appendix D](../PROBLEM.md#appendix-d-leap-conf-format), [key reference](../../configs/README.md)).
   Errors are `file:line:col: error: ...`, and you collect up to 20 of them.
9. **Error-strategy ADR.** Classify outcomes as *error* (expected failure: return a value),
   *exceptional* (control plane: throw), or *bug* (contract violation: assert, with defined
   per-build behavior). Define what `LEAP_ASSERT` does in each preset. Decide which config stage
   throws and which accumulates.
10. **Fuzzers.** Fuzz the MAC decoder, RLC reassembly (input is a sequence of segments), the UDP
    parser, and the config parser (with a token dictionary). Add a **round-trip fuzzer**:
    structured input → encode → decode → compare, which finds *encoder* bugs too. Commit the seed
    corpora.

## Acceptance gates

- [ ] Every fuzzer runs ≥ 10 minutes clean under ASan+UBSan. Corpora are committed, and every
      crash found during development is a regression test.
- [ ] Round-trip property: for random valid subPDU lists and any TBS from the table,
      `decode(encode(x)) == x`, and the PDU is exactly `TBS/8` bytes.
- [ ] RLC-lite property (≥ 10⁶ cases): random SDU sizes and TB budgets **including tiny ones
      (3..10 bytes)**, then segment, randomly reorder and drop, and reassemble. The result is only
      complete, correct SDUs, and no TB budget is ever exceeded.
- [ ] CRC-32C: check value, HW == SW on 10⁴ random buffers, benchmark in the report.
- [ ] All four [`configs/`](../../configs/) files parse and validate. A suite of ≥ 25 invalid
      configs checks the exact error message *and* location for each.
- [ ] Data-path codecs are `noexcept` and allocation-free (`ScopedAllocationGuard` tests).
- [ ] Drill 05 RCA committed, and the LCID table checked against TS 38.321 (note any discrepancy).

## Traps the reviewer will probe

- `std::string_view` into a buffer that dies before the AST does.
- `off + len > size` overflowing, compared with `len > size - off` after checking `off <= size`.
- TBs larger than 65 535 bytes (2-layer, 273-PRB, high MCS) and every 16-bit length in sight.
- 1 or 2 bytes left in the TB: no SDU subheader fits. What do you write?
- Constructing a `bool` (or an enum) from an arbitrary wire byte.
- `throw e;` vs `throw;` (slicing). Catching by value.
- `std::from_chars` for floating point: check your standard library's support, and remember locale
  independence.

## Defend your design

1. Why `expected` on the data path but exceptions in config? What does a thrown exception actually
   cost, and what does a *non-thrown* one cost ("zero-cost" EH tables)?
2. Where is every bounds check, and why is nothing checked twice on the hot path?
3. How do you know your fuzzers reach deep code? Show a coverage report of the fuzz corpus
   (`-fprofile-instr-generate` + `llvm-cov`).
4. What is the lifetime contract of the decoder's views, and how does (or doesn't) the type system
   enforce it?
5. How does the config parser report *all* errors without a cascade of nonsense errors?

## Stretch (Distinction)

- Structure-aware fuzzing for MAC PDUs (`LLVMFuzzerCustomMutator`).
- "Did you mean `max_layers`?" suggestions using edit distance.
- Slice-by-8 software CRC, with a comparison table against byte-wise and hardware versions.
- A bit-exact DCI format 1_1 packer for one fixed configuration (TS 38.212 §7.3.1.2.2).

## Reading

- libFuzzer documentation (llvm.org/docs/LibFuzzer.html), and *The Fuzzing Book*
  (fuzzingbook.org), chapters on coverage and grammars.
- Andrei Alexandrescu, "Systematic Error Handling in C++" (C++ and Beyond 2012): the origin of
  `Expected`.
- Herb Sutter, P0709 "Zero-overhead deterministic exceptions": read it for the *why*.
- Robert Nystrom, *Crafting Interpreters*, ch. 4–6 (free online): scanning and parsing.
- TS 38.321 §6.1.2–6.1.3, TS 38.322 §6.2.2.3.
