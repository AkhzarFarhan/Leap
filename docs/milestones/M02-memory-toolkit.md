# M02: Memory & Ownership Toolkit

**Effort:** ~2 weeks · **Prerequisites:** M01 · **Drills first:** [01](../../drills/01-retx-ghosts/) (if not done), [09](../../drills/09-slow-admission/)

## Goal

Build the allocation-free building blocks the hot path will stand on (pools, generational
handles, ref-counted buffers, arenas, inline type erasure), and the instrumentation that **proves**
the hot path never touches the heap.

## Why it matters

`malloc` on a real-time path means unbounded latency, lock contention inside the allocator, and
fragmentation over weeks of uptime. Dangling pointers to UE contexts after detach (Drill 01) are
one of the most common L2 crash classes. Production gNB, trading and game engines all pre-allocate
and use handles. You'll build these primitives yourself, so you understand exactly what the
standard library does and doesn't give you.

## Concepts you will exercise

Object lifetime (storage vs object) · placement new and explicit destructor calls ·
`std::launder` (when it is and isn't needed) · alignment (`alignof`, `alignas`, over-aligned
types) · RAII · rule of 0/3/5 · move semantics and `noexcept` · `std::move_if_noexcept` ·
`unique_ptr` with custom deleters (and their size cost) · intrusive vs non-intrusive reference
counting · `shared_ptr` internals (control block, `make_shared`, the aliasing constructor,
`weak_ptr`) · `std::pmr` · free lists · generational handles (slot map) · type erasure with small
buffer optimization · perfect forwarding · replacing global `operator new`.

## Tasks

1. **`FixedPool<T>`.** Fixed capacity set at construction, then O(1) `acquire` (in-place
   construction with perfect forwarding) and `release`, an embedded free list, and zero
   allocations after construction. In ASan builds, poison released storage
   (`__asan_poison_memory_region`).
2. **`PoolPtr<T>`.** Unique ownership that returns the object to its pool on destruction. Measure
   its `sizeof`. Explain why a stateful deleter costs space, and how you could get it down to one
   pointer.
3. **`SlotMap<T>` with `Handle{index, generation}`.** O(1) insert, erase and lookup. Looking up a
   stale handle returns "not found" and is **never UB**. Handles are trivially copyable and
   8 bytes. This is your UE context storage, and the real answer to Drill 01.
4. **`RcBuffer`.** An intrusive, ref-counted, pooled byte buffer: the TB that HARQ keeps for
   retransmission *and* the PHY emulator decodes. Make the counting policy a template parameter
   (non-atomic now, atomic in M07).
5. **`SlotArena`.** Per-slot scratch memory using `std::pmr::monotonic_buffer_resource` over a
   pre-allocated buffer, with `null_memory_resource()` upstream so that overflow is *loud*. Reset
   it every slot. Demonstrate `std::pmr::vector` in scheduler scratch code.
6. **`InplaceFunction<R(Args...), Capacity>`.** A move-only, type-erased callable with no heap
   allocation. Too-large callables are rejected by `static_assert`, and moves are `noexcept`. It
   will carry control commands to slot workers.
7. **`AllocationTracker`.** Replace global `operator new`/`delete`, *all* the required overloads
   (sized, aligned, nothrow, array), in a test-support library, with per-thread counters. Add an
   RAII `ScopedAllocationGuard` that fails the test if anything allocates on this thread in its
   scope.
8. **`Probe`.** An instrumented test type that counts copies, moves and destructions, used to
   unit-test the value semantics of every container above.

## Acceptance gates

- [ ] Unit tests cover the edge cases: pool exhaustion; double release and foreign-pointer release
      (debug assertion); stale handle after erase and reinsert into the same slot;
      `InplaceFunction` with move-only captures; **`T`'s constructor throwing during
      `acquire`/`emplace` leaves the container unchanged** (strong guarantee).
- [ ] `ScopedAllocationGuard` tests prove that steady-state use of every toolkit type allocates
      nothing.
- [ ] `static_assert`s: nothrow-move for every movable type, `sizeof(Handle) == 8`, plus every
      size you claim.
- [ ] Benchmarks with analysis: `FixedPool` vs `new`/`delete` vs
      `std::pmr::unsynchronized_pool_resource`; `SlotMap` lookup vs `std::unordered_map`;
      `InplaceFunction` vs `std::function` (construct and invoke).
- [ ] ASan clean. Drill 01 and Drill 09 RCAs committed.

## Traps the reviewer will probe

- Putting storage back on the free list *before* running the destructor, or a destructor that
  throws.
- Over-aligned `T` in a pool built on `std::byte` storage.
- The free list's `next` pointer living inside dead object storage. How do you do that *legally*?
- Generation counter overflow: what happens after 2³² reuses of one slot? After 2¹⁶ if you squeeze
  the handle?
- `memcpy`-ing the buffer of an `InplaceFunction` that holds a non-trivially-copyable lambda.
- `operator new` replacement that allocates (recursion), isn't thread-safe, or touches a
  `thread_local` with a dynamic initializer.
- `make_shared` keeping the whole block alive while `weak_ptr`s exist.

## Defend your design

1. Why a slot map rather than `vector<unique_ptr<Ue>>` or `unordered_map<Rnti, Ue>`? RNTI is
   16 bits, so why not a 65536-entry direct-indexed array? Weigh memory, cache behavior and
   safety under RNTI reuse.
2. Intrusive refcount vs `shared_ptr`: costs (size, atomics, allocations), and the cases where
   `shared_ptr` *is* the right tool.
3. Walk through exactly what your pool does when `T`'s constructor throws.
4. Where would `std::launder` be required in your code, if anywhere? Justify the answer either way.
5. `pmr` uses virtual dispatch. When is a statically typed allocator better?

## Stretch (Distinction)

- Cross-thread release with a lock-free (Treiber stack) free list, plus an ABA analysis. Or argue
  convincingly why your design never releases across threads.
- A huge-page backed arena (`mmap` with `MAP_HUGETLB` or `madvise(MADV_HUGEPAGE)`) with a fallback,
  and a measured TLB-miss difference.
- An `std::allocator`-compatible `PoolAllocator<T>` that works with `std::list`/`std::map`, with
  tests for the propagation traits.

## Reading

- Scott Meyers, *Effective Modern C++*, Items 17–25 (special members, move, forwarding) and
  18–22 (smart pointers).
- Arthur O'Dwyer, "Back to Basics: RAII and the Rule of Zero" (CppCon 2019) and his blog posts on
  `pmr` and `std::function` internals.
- Pablo Halpern & John Lakos, "Value Proposition: Allocator-Aware Software" (CppCon 2019).
- Allan Deutsch, "Slot Map" (C++Now 2017), and P0661.
- cppreference: *Object lifetime*, *new expression* (placement), `std::launder`,
  *replaceable allocation functions*.
