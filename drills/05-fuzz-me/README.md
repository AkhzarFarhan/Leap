# Drill 05: Fuzz Me

**Incident.** The DL MAC PDU parser (used by the UE emulator to decode transport blocks) passes all
its unit tests. The security team ran a fuzzer against it for a lunch break and filed three bugs,
with a note: "you should have found these yourselves".

**Build & run**

```bash
cmake -S drills/05-fuzz-me -B build/drills/05 && cmake --build build/drills/05 && ./build/drills/05/mac_pdu_tests
# Fuzzer (Clang only):
CXX=clang++ cmake -S drills/05-fuzz-me -B build/drills/05-fuzz && cmake --build build/drills/05-fuzz
./build/drills/05-fuzz/fuzz_mac_pdu -max_total_time=60
```

**Your mission**

1. The fuzz target is under-instrumented. Fix the build so the fuzzer can see memory errors and
   undefined behavior, not just segfaults.
2. Find **at least three distinct defects** (different root causes, not three crashes of the same
   bug). For each: the crashing input (hex), the sanitizer report, and the root cause.
3. One of them violates the C++ object model even though it "works" on x86. Explain which rule,
   and how to read a big-endian 16-bit field correctly and portably (no UB, no `ntohs` on a cast
   pointer).
4. Fix all of them; add each crashing input as a unit test (a fuzz *corpus regression*).
5. Run the fixed fuzzer for 10 minutes with `-max_len=70000`. Why does max_len matter for NR?

<details><summary>Tool hint (after 30 min)</summary>

`-fsanitize=fuzzer,address,undefined`. Look at every read of `pdu[...]` and ask: "who proved this
index is in range?" Then look at every integer type that holds a sum.
</details>
