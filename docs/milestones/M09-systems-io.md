# M09: Systems I/O: Ingress, Telemetry, Control Socket, Signals

**Effort:** ~2 weeks · **Prerequisites:** M08

## Goal

Connect `leapd` to the outside world with Linux primitives (UDP ingress, a control socket, shared
memory telemetry, signals) such that **nothing outside can disturb slot timing or crash the
process**.

## Why it matters

Real systems die at their edges: a slow client, a full socket buffer, a signal at the wrong time,
a reader process that crashed while holding "the lock". Systems programming is the art of
handling every `errno`.

## Concepts you will exercise

File descriptors and RAII (`UniqueFd`) · `errno`, `EINTR`, `EAGAIN` · non-blocking I/O · `epoll`
(level- vs edge-triggered) · UDP batching (`recvmmsg`/`sendmmsg`, `SO_RCVBUF`, `SO_RXQ_OVFL`,
`MSG_TRUNC`) · Unix stream sockets (framing, partial I/O, many clients, slow clients) · POSIX shared
memory (`shm_open`, `ftruncate`, `mmap`, `shm_unlink`) · seqlocks and their memory-model subtleties
· atomics in shared memory (lock-free, address-free) · `std::atomic_ref` · signals
(async-signal-safety, `sigaction`, `signalfd`) · `SIGPIPE` · standard-layout / trivially-copyable
types across processes · backpressure and the single-writer principle.

## Tasks

1. **RAII and syscall wrappers:** `UniqueFd`, `MappedRegion`, and `expected`-returning syscall
   wrappers that handle `EINTR` uniformly.
2. **Ingress thread:** non-blocking UDP, `epoll`, `recvmmsg` with batches ≥ 32, and the M03
   parser. Valid SDUs travel via SPSC queues to the worker that owns the UE (**single-writer**:
   ingress never touches UE state). Full queues mean drop and count, never block.
3. **`leap-trafficgen`:** traffic models, `sendmmsg`, rate pacing, `--rate-scale`.
4. **Telemetry** ([PROBLEM B.2](../PROBLEM.md#b2-shared-memory-telemetry)): a shared-memory layout
   with a seqlock or double buffer, published at 10 Hz from per-thread stats (no shared counters on
   the hot path). **`leap-top`** renders per-cell KPIs and the top-N UEs in the terminal.
5. **Control socket** ([B.3](../PROBLEM.md#b3-control-protocol-leapctl--leapd)) with `epoll`:
   framing, ≥ 8 clients, request size limits, idle timeouts. Commands travel to workers via MPSC +
   `InplaceFunction` (M02), and responses are sent after the change takes effect at a slot
   boundary. Implement `stats`, `ue show`, `cell show` and `shutdown` now; mutations come in M11.
6. **Signals:** SIGINT/SIGTERM via `signalfd` (or a `sigwait` thread) trigger graceful shutdown
   (FR-13). `SIGPIPE` is ignored. SIGHUP requests a reload (a no-op until M11).
7. **Real time, end to end:** `leapd --realtime` + `leap-trafficgen` + `leap-top`. Also implement
   `--record`, which logs inputs (FR-12). Replay comes in M12.

## Acceptance gates

- [ ] **1-hour real-time run** of `reference.conf` with `leap-top` attached. The fd count is
      stable (`/proc/<pid>/fd`), RSS is stable, there are 0 integrity errors, and NFR-3 still holds.
- [ ] NFR-8 ingress capacity measured and reported.
- [ ] **Robustness suite.** In every case, `leapd`'s slot latency histogram is unchanged:
  - `kill -9` `leap-top` in a loop
  - 100 idle `leapctl` connections
  - a client sending 10 MB without a newline
  - fuzzed UDP datagrams from a test sender
- [ ] Shutdown under load completes in ≤ 100 ms, and the exit is valgrind-clean.
- [ ] Seqlock ADR with the memory-order argument for both sides. Explain how you keep it TSan-clean
      without lying to TSan.

## Traps the reviewer will probe

- Edge-triggered `epoll` without draining to `EAGAIN`.
- `recvmmsg` returning partial batches. Oversized datagrams.
- Seqlock readers doing plain (non-atomic) reads of the protected data. That is a data race, so UB,
  *even if the version check would reject the result*.
- `printf`, `malloc` or a mutex inside a signal handler.
- `SIGPIPE` killing `leapd` when a `leapctl` client disconnects mid-response.
- `std::atomic` in shared memory that isn't `is_always_lock_free`.
- A stale Unix socket path after a crash (`EADDRINUSE`).
- The slot path waiting on anything the control plane does.

## Defend your design

1. Trace one SDU from the NIC to the UE buffer: copies, syscalls, queue hops. Could it be zero-copy?
2. Seqlock: why is a retried read safe? What is in the version counter, and which memory orders do
   each side need?
3. How do you *guarantee* a slow or malicious control client can't affect slot timing?
4. Walk through your SIGTERM path, step by step, thread by thread.

## Stretch (Distinction)

- `io_uring` ingress via raw syscalls, benchmarked against `epoll` + `recvmmsg`.
- `SO_BUSY_POLL` or AF_XDP experiments.
- A Prometheus text exporter (localhost HTTP) that reads the same telemetry snapshot.

## Reading

- Michael Kerrisk, *The Linux Programming Interface*, ch. 20–22 (signals), 49 (memory mappings),
  54 (POSIX shared memory), 56–61 (sockets), 63 (alternative I/O models).
- Hans Boehm, "Can Seqlocks Get Along With Programming Language Memory Models?" (MSPC 2012).
- Cloudflare blog, "How to receive a million packets per second".
