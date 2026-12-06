# M07: Concurrency: The Parallel Slot Pipeline

**Effort:** ~3 weeks · **Prerequisites:** M06 · **Drills first:** [03](../../drills/03-release-hang/), [07](../../drills/07-friday-freeze/)

## Goal

Parallelize slot processing across cells and CA groups with lock-free communication, **and keep
the trace bit-identical to the single-threaded run** for any thread count.

## Why it matters

This is the milestone that separates "knows `std::thread`" from "can be trusted with a
multi-threaded real-time system". Determinism under parallelism forces you to *understand*
ownership and ordering, not just sprinkle mutexes until TSan goes quiet.

## Concepts you will exercise

The C++ memory model (sequenced-before, synchronizes-with, happens-before, the definition of a data
race) · atomics and every memory order (and why not `consume`) · fences · lock-free vs wait-free ·
Lamport SPSC rings · Vyukov MPSC queues · false sharing and
`std::hardware_destructive_interference_size` · ABA · `std::jthread` and `std::stop_token` ·
`std::latch` and `std::barrier` (and their completion functions) · `condition_variable` (spurious
and lost wakeups) · C++20 `atomic::wait`/`notify` · why user-space spinlocks are dangerous ·
Amdahl's law · deterministic parallelism (fixed partition + ordered merge) · TSan's limits ·
stress and chaos testing.

## Tasks

1. **`SpscRing<T, N>`:** power-of-two capacity, cached indices, cache-line separation,
   acquire/release only, batch push/pop. It must be correct for non-trivially-copyable `T`
   (construct in place, destroy on pop). Benchmark it against `std::mutex` + `std::deque`.
2. **`MpscQueue<T>`** for control commands and cross-thread events. It must not allocate (bounded,
   or intrusive with pool-backed nodes).
3. **Threading architecture ADR.** Choose your own design, for example a coordinator plus one
   worker per CA group, or per cell using your M06 plan/commit protocol, plus PHY/UE emulator,
   traffic and trace-writer threads. Use `std::jthread` + `std::stop_token` throughout, and
   synchronize slot phases with `std::barrier` or your own phase counter.
4. **CA across threads.** If cells of one CA group run on different threads, cross-cell
   coordination must be race-free **and** deterministic.
5. **Atomic `RcBuffer` policy** (M02), wherever a TB is shared across threads.
6. **Deterministic trace merge:** per-thread pre-sized buffers, merged in canonical order by the
   trace writer.
7. **Shutdown:** prompt (≤ 100 ms), no lost trace records, every thread joined, and tested.
8. **Chaos mode** (`--chaos-seed S`, test builds only): random yields and sleeps at defined
   points. Determinism must hold under chaos.

## Acceptance gates

- [ ] **TSan clean:** the full test suite, `ci.conf` for 50 000 slots, and `reference.conf` for
      20 000 slots at `--threads 4`, with chaos on.
- [ ] **Deterministic:** `sha256(trace)` is identical for `--threads 1, 2, 4, 8`, with and without
      chaos (≥ 5 chaos seeds), on `ci.conf` and `reference.conf`.
- [ ] SPSC benchmark: report throughput at batch sizes 1 and 32 against the mutex queue, plus the
      single-element handoff latency (p50, p99). Explain the results.
- [ ] Every `memory_order` is commented with its pairing, and the ADR has a written proof sketch of
      SPSC correctness.
- [ ] Virtual-time speedup from 1 to 4 threads on `reference.conf`. Measure the serial fraction and
      explain the gap from linear.
- [ ] Drill 03 and Drill 07 RCAs committed.

## Traps the reviewer will probe

- Loading the other side's index with `relaxed` and then reading the slot's data.
- Advancing the index before the element is destroyed or moved out.
- What a `std::barrier` completion function may touch, and which thread runs it.
- A stop request that doesn't wake a thread blocked on a barrier or a condition variable.
- RNG keys that silently depend on which thread processes which UE.
- Per-thread trace buffers that grow (allocation) or block (backpressure).
- `std::atomic<double>::fetch_add` in a hot loop. What does it compile to?
- Code that is correct only because x86 is TSO. Would it survive ARM?
- TSan only reports races that actually *execute*. Do your tests exercise the interleavings?

## Defend your design

1. Draw the thread diagram: threads, queues and their capacities, and who owns which data in which
   phase. How many synchronization points per slot, and what does each cost (measured)?
2. Prove the SPSC ring correct: for every acquire, name the release it synchronizes with and what
   that publishes.
3. Why is your parallel run deterministic, and what single change would break it?
4. One worker is slow (a straggler). Does it stall every cell? Should it?
5. Global per-slot barrier or independent per-CA-group pipelines: which did you choose, and why?

## Stretch (Distinction)

- Run the TSan suite on ARM64 (QEMU user-mode or a cloud instance) and report anything found.
- Model-check your SPSC/MPSC with Relacy or CDSChecker, or write a brute-force interleaving tester
  for a reduced model.
- Intra-cell parallelism for huge cells (PF metrics over 4096 UEs split across threads) with a
  deterministic reduction.

## Reading

- Anthony Williams, *C++ Concurrency in Action* (2nd ed.), ch. 5 (memory model) and ch. 7
  (lock-free).
- Herb Sutter, "atomic<> Weapons" (C++ and Beyond 2012, two parts). Essential.
- Jeff Preshing's blog: "An Introduction to Lock-Free Programming", "Acquire and Release
  Semantics", "The Synchronizes-With Relation".
- Dmitry Vyukov, 1024cores.net: the queue articles.
- Fedor Pikus, "C++ atomics, from basic to advanced. What do they really do?" (CppCon 2017).
- Erik Rigtorp, "Correctly implementing a spinlock in C++" and the `SPSCQueue` notes (rigtorp.se).
