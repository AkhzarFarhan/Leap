# M11: Control Plane & Exception Safety

**Effort:** ~2 weeks · **Prerequisites:** M10 · **Drills first:** [10](../../drills/10-half-configured/)

## Goal

Runtime reconfiguration with **transactional semantics**. A rejected change changes nothing. An
accepted change appears atomically at a slot boundary, across every thread it touches. No failure,
including `std::bad_alloc` at any point, can corrupt a running cell.

## Why it matters

O&M is where "rarely executed" code meets a live network. Half-applied configurations are a
notorious source of outages. The exception-safety guarantees (basic, strong, nothrow) are the
vocabulary senior C++ engineers use to reason about failure, and this milestone makes you use them
for real.

## Concepts you will exercise

Abrahams' exception-safety guarantees · commit-or-rollback · copy-and-swap · scope guards
(`scope_exit`/`scope_fail`) · `noexcept` as a contract (and `std::terminate`) · immutable
snapshots · RCU-style publication (`std::atomic<std::shared_ptr<const T>>`, or your M10
reclamation) · the Command pattern · separating validation from application · resource
reservation · fault-injection testing.

## Tasks

1. **Mutating commands:** `ue add`, `ue del`, `ue reconf`, `config reload`, plus `cell policy` from
   M10. Decide which gNB-level tunables are hot-reloadable and document why.
2. **Transaction design.** The control thread builds and validates the change off the slot path;
   it may allocate and may throw. It *reserves* every resource the change needs (pool entries, HARQ
   entities, buffer quota). It produces an immutable change set and posts it. Workers apply it at
   the next slot boundary using **nothrow operations only**. A CA UE's change spans several cells,
   possibly on several threads, and must still appear atomically at one slot.
3. **Config snapshots:** workers read tunables through an immutable snapshot published RCU-style.
   Old snapshots are reclaimed safely, **off the slot path**.
4. **UE removal:** in-flight HARQ, buffers, pending CEs, the `U op=del` record, and stale handles
   everywhere, including SDUs for that UE already sitting in ingress queues. RNTI reuse in the very
   next slot must be safe.
5. **Fault-injection harness.** For every command type, inject:
   - (a) allocation failure: the N-th allocation throws, for N = 1, 2, ... until success
   - (b) validation failure at each validation step
   - (c) pool exhaustion

   After each failure, assert that the canonical state dump is **identical** to before, LSan
   reports nothing, and the cell keeps scheduling.
6. **Exception audit:** a table of every function that can throw, every `noexcept` function, and
   every `catch` site with its purpose. Expect very few catch sites.

## Acceptance gates

- [ ] The fault-injection suite passes for all commands under ASan.
- [ ] **Rapid fire:** 10 000 random valid and invalid commands at 1 kHz during a real-time
      `reference.conf` run. NFR-3 holds, `leap-verify` passes, there are 0 `E` records, and every
      `OK <slot>` response matches the trace.
- [ ] **RNTI reuse:** `ue del` then `ue add` with the same RNTI in consecutive slots, with traffic in
      flight, gives no misdelivered SDU (checked by the integrity oracle).
- [ ] Control command response latency p50/p99 is measured and bounded.
- [ ] Drill 10 RCA committed.

## Traps the reviewer will probe

- A CA reconfiguration applied on cell 0's thread in slot n and on cell 1's thread in slot n+1.
- An ingress queue entry for a UE that no longer exists, or that exists again with the same RNTI.
- A `noexcept` function calling something that may throw. That compiles, then terminates at
  runtime.
- Copy-and-swap where the "swap" touches pools and isn't actually nothrow.
- `std::atomic<std::shared_ptr>`: check its availability in your standard library, and note that it
  is typically **not lock-free**. What does that mean on the slot path?
- Freeing old snapshots on a slot worker. Deallocation is heap activity too (NFR-4).

## Defend your design

1. For `ue reconf` that adds an SCell: list every step, the thread that runs it, which steps can
   fail, and why a failure at each point leaves everything unchanged.
2. Where are your catch sites, and why exactly there?
3. Who reclaims old snapshots, when, and why is that safe?
4. What bounds a control command's response latency?

## Stretch (Distinction)

- RRC-like two-phase reconfiguration: the new config applies only after an emulated UE
  acknowledgment, so the gNB must run both configs until the switch.
- A journal of accepted changes (append + an explicit `fsync` policy), replayed on restart.
- Contract macros (`LEAP_PRE`/`LEAP_POST`) with ignore/observe/enforce semantics modelled on the
  C++26 contracts design (P2900).

## Reading

- David Abrahams, "Exception-Safety in Generic Components" (1998).
- Herb Sutter, *Exceptional C++*: the exception-safety items.
- Jon Kalb, "Exception-Safe Code" (CppCon 2014, three parts).
- Andrei Alexandrescu, "Declarative Control Flow" (CppCon 2015): `scope_exit`, `scope_fail`.
