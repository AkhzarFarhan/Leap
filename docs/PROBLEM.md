# LEAP: Problem Statement

> **LEAP** stands for *Low-latency Engine for Air-interface Packet scheduling*.
> You will build a 5G NR gNB MAC downlink scheduler with Carrier Aggregation: deterministic,
> real-time, multi-threaded and plugin-extensible, in modern C++, starting from an empty directory.

This document is the **specification**. It says *what* the system must do and *how well*. It does
not say *how*: the design is yours, and the reviewer will make you defend it. The order of work
is in [`milestones/`](milestones/). How you are assessed is in [REVIEW.md](REVIEW.md).

---

## 1. The story

You are the founding engineer of the L2 team at a startup building a software-defined 5G NR base
station for private networks (factories, ports, mines). The DU's MAC runs on commodity x86-64
Linux, not on a DSP with an RTOS. The radio hardware is six months away. Until then the company
needs **LEAP**: a high-fidelity emulator of the gNB MAC downlink, which will later become the
production scheduler core. LEAP includes the scheduler, HARQ, link adaptation, Carrier Aggregation
and MAC PDU assembly. It is driven by real traffic over UDP and by an emulated PHY and UE.

LEAP must run in two modes:

- **Virtual time**: as fast as possible, for regression and capacity studies, with bit-exact
  reproducibility.
- **Real time**: against a wall clock with a hard per-slot deadline, as the production core will.

The CTO's non-negotiables:

1. **Deterministic.** The same config, seed and inputs give a bit-identical output trace for any
   number of threads.
2. **Real-time.** Per-slot work finishes within the deadline at p99.99 under the reference load.
3. **Safe.** No undefined behavior, no data races, no leaks. The code is sanitizer-clean and
   fuzzed, and external input can never crash it.
4. **Extensible.** New scheduling policies ship as plugins and can be swapped without restarting
   a cell.
5. **Observable.** Live KPIs are available without perturbing the hot path.
6. **Operable.** UEs and cells can be reconfigured at runtime. A bad request can never corrupt a
   running cell.

A scheduler that segfaults takes down a cell carrying hundreds of users. Treat every line
accordingly.

---

## 2. System overview

```
                        ┌───────────────────────────── leapd ──────────────────────────────┐
 leap-trafficgen ─UDP──▶│ Ingress ──▶ UE DL buffers ──▶ Slot workers (cells / CA groups) ──▶│──▶ PHY + UE
                        │                 ▲                   │        ▲                    │    emulator
 leapctl ──unix sock───▶│ Control plane ──┘ (config snapshot) │        │ HARQ-ACK, CQI ◀────│◀──┘
                        │                                     ▼                             │
                        │ Telemetry ──▶ shared memory ────────────────────────────────────▶ │──▶ leap-top
                        │ Plugins: libleap_policy_*.so        Trace / record ──▶ files      │
                        └──────────────────────────────────────────────────────────────────┘
                                                   │ trace          │ record
                                                   ▼                ▼
                                             leap-verify       leap-replay
```

| Deliverable | Kind | Purpose |
|---|---|---|
| `libleap_core` | static library | Domain model, scheduler engine, codecs, memory toolkit. Most of your code lives here. |
| `leapd` | executable | The daemon: config, threads, ingress, control socket, telemetry, trace. |
| `libleap_policy_{rr,pf,maxci}.so` | plugins | Scheduling policies loaded at runtime. |
| `leap-trafficgen` | executable | Sends DL traffic to `leapd` over UDP using the configured traffic models. |
| `leapctl` | executable | Control-plane CLI over a Unix domain socket. |
| `leap-top` | executable | Live KPI viewer that reads `leapd`'s shared-memory telemetry. |
| `leap-verify` | executable | Offline conformance checker for trace files (§8). |
| `leap-replay` | executable | Re-runs a recorded real-time session in virtual time (FR-12). |
| tests, benchmarks, fuzzers | executables | GoogleTest, Google Benchmark, libFuzzer. |

The component split inside `leapd` above is *logical*. How many threads you use, who owns which
data, and how the components communicate are **your design decisions**. You will record them as
ADRs (Architecture Decision Records) and defend them in review.

---

## 3. Domain model: the LEAP air-interface model v1

LEAP models a **simplified NR Rel-15 downlink**. Where LEAP deviates from 3GPP, **this document
wins**: it is the spec for this project. Spec references are given for the curious. All 3GPP
specifications are free to download from 3GPP and ETSI. Use **only public specifications**, never
an employer's code or documents.

> **Coming from LTE?** Here is what changes:
>
> | | LTE | NR / LEAP |
> |---|---|---|
> | Slot | 1 ms subframe | 0.5 ms slot (numerology µ=1) |
> | HARQ processes | 8 | 16 |
> | HARQ-ACK timing | fixed n+4 | `K1` (configurable, 1..8 slots) |
> | MAC subheaders | all at the front of the PDU | in front of each subPDU |
> | SCell activation | MAC CE | MAC CE, with LEAP-defined timing (§3.12) |
>
> Your CA experience applies almost directly. The C++ is the hard part.

### 3.1 Time

- Numerology µ=1: SCS 30 kHz, **slot = 500 µs**, 2 slots per subframe, **20 slots per frame**.
- On-air time is `(SFN, slot)` with SFN in 0..1023. That gives `20 × 1024 = 20480` slots per
  hyperframe cycle, which wraps every **10.24 s**.
- Internally every component also needs an unambiguous **absolute slot index** (monotonic,
  64-bit, starting at 0 when `leapd` starts). Trace records use the absolute index.
- **Requirement:** all behavior must be correct across at least 3 SFN wraps. (See Drill 02.)

### 3.2 Cells (carriers)

A gNB has 1..16 **cells**. Each cell is one component carrier with:

| Parameter | Range | Notes |
|---|---|---|
| `id` | 0..15 | |
| `bandwidth_mhz` | {10,15,20,25,30,40,50,60,70,80,90,100} | gives `N_PRB` (Appendix A.1) |
| `max_layers` | 1..2 | |
| `max_ues_per_slot` | 1..16 | models the PDCCH capacity: at most this many DCIs per slot |
| `ca_group` | 0..3 | a UE's serving cells must all be in one CA group |
| `policy` | string | scheduling policy plugin name |

The whole carrier bandwidth is one BWP that starts at PRB 0. PDSCH uses 12 symbols with 12 DMRS
REs per PRB and no extra overhead (for TBS, see §3.10).

### 3.3 UEs

- C-RNTI in `0x0001..0xFFEF`. At most **4096** UEs per gNB.
- Each UE has 1 **PCell** and 0..3 configured **SCells**, all in the same CA group. SCells have
  SCellIndex 1..3 in configuration order.
- `max_layers` in 1..2. The layers used are `min(ue.max_layers, cell.max_layers)`; there is no
  rank adaptation.
- UEs can be added, removed and reconfigured at runtime (FR-8). An RNTI may be **reused** after
  removal, and nothing may confuse the old UE with the new one.

### 3.4 Logical channels and DL buffers

- LCIDs: 1 (SRB1), 2 (SRB2), 4..7 (DRBs). Priority is 1..16, where a lower value means a higher
  priority. Defaults: SRB1=1, SRB2=2, DRB=8.
- Each LC holds a FIFO of **SDUs** (16..9000 bytes each).
- Each LC has a `buffer_limit_bytes` (default 1 MB). An arriving SDU that would exceed it is
  dropped (tail drop) and counted. All DL buffers share one pre-sized pool (`sdu_pool_mb`). If the
  pool is exhausted, the SDU is dropped and counted with reason `pool_exhausted`, and nothing is
  allocated.
- **Logical channel prioritization** when filling a TB: strict priority by LC priority, FIFO
  within an LC, and LCs of equal priority served round-robin across TBs. Segmentation is allowed
  (§3.5).

### 3.5 RLC-lite (segmentation)

RLC is out of scope, except for the segmentation an NR RLC UM entity would do. Each MAC SDU carries
an RLC-lite header modelled on NR RLC UM with a 12-bit SN (TS 38.322 §6.2.2.3):

```
Complete SDU (SI=00):         | SI(2)=00 | R(6)=0 |                                  → 1-byte header
First segment (SI=01):        | SI(2)=01 | R(2)=0 | SN[11:8](4) | SN[7:0](8) |        → 2-byte header
Last (SI=10) / middle (SI=11):| SI(2)    | R(2)=0 | SN[11:8](4) | SN[7:0](8) | SO(16) | → 4-byte header
```

- SN is per (UE, LC), increments by 1 per SDU that gets segmented, and wraps modulo 4096.
- SO is the byte offset of the segment within the SDU, big-endian.
- The header size depends on whether and how you segment. Your byte budgeting must account for it
  exactly, together with the MAC subheader size (§3.11). This is a classic source of
  off-by-a-few-bytes TB overflows.

### 3.6 HARQ

- Each UE has **16 HARQ processes per serving cell**.
- Timeline: the PDSCH is in slot `n`. HARQ-ACK is reported in slot `n + K1` (`K1` is configurable,
  default 4). It can influence scheduling decisions for slots `≥ n + K1 + 1`.
- At most **4 transmissions** per TB (1 new + 3 retransmissions). The redundancy version sequence
  is `rv = 0, 2, 3, 1` for transmissions 1..4.
- NDI toggles for every new TB on a process. A retransmission keeps the NDI.
- **LEAP simplification:** a retransmission uses the same MCS, PRB count, layers and TBS as the
  first transmission, on the same cell. The PRB *position* may change.
- A TB NACKed on its 4th transmission is lost and counted in the residual BLER. Its data is gone,
  because RLC-lite has no ARQ.
- Retransmissions take priority over new data on the same cell. Both count toward
  `max_ues_per_slot`.
- If no HARQ process of a UE on a cell is free, the UE cannot get new data on that cell in that
  slot. This "HARQ stall" is counted.

### 3.7 Channel model (emulated PHY)

This is a model, not reality. Its purpose is to give the scheduler something realistic to adapt
to.

- Each (UE, cell) pair has a mean SINR `μ` in dB, from config.
- Fading is a per-slot AR(1) process: `x[n] = ρ·x[n−1] + sqrt(1−ρ²)·σ·z[n]`, with `z ~ N(0,1)`.
  Then `sinr[n] = μ + x[n]`. Defaults: `ρ = 0.995`, `σ = 4 dB`, `x[0] = 0`. The process advances
  every slot whether or not the UE is scheduled.
- **CQI reporting:** every `cqi_period` slots (default 10), the UE measures `sinr[n]`. The report
  is quantized to 1 dB, clamped to [−10, 30], and becomes available to the scheduler at
  `n + cqi_delay` (default 4) for slots after that.
- **Decoding:** a TB at MCS `m` on its `k`-th transmission in slot `n` is decoded with effective
  SINR `s = sinr[n] + 10·log10(k)` (simplified chase combining). The probability of a NACK is
  `BLER(s, m) = 1 / (1 + exp(2.0 · (s − γ(m))))`, where
  `γ(m) = 10·log10(2^SE(m) − 1) + 1.0` dB and `SE(m) = Qm · R` from the MCS table (Appendix A.2).
- **Randomness must be a pure function of its key.** Every random draw must come from a
  counter-based generator keyed by `(seed, rnti, cell, absolute_slot, stream)`. Here `stream`
  distinguishes the uses: channel fading, HARQ decoding, traffic, config expansion. A draw must
  never depend on which thread asked, or in what order. (Suggested: SplitMix64 or Philox. Implement
  it yourself.) Gaussians come from Box-Muller.

### 3.8 Link adaptation

- `mcs = max { m ∈ 0..27 : γ(m) ≤ cqi_sinr + olla_offset }`, or 0 if no MCS qualifies.
- **OLLA** (outer-loop link adaptation) is updated only by first transmissions. An ACK adds
  `Δup`, a NACK subtracts `Δdown = 0.5 dB`, and `Δup = Δdown · BLER_t / (1 − BLER_t)` with target
  `BLER_t = 0.1`. Clamp the offset to [−10, +5] dB.
- The first-transmission BLER per cell must converge to 10% ± 2% under the reference load (a
  model sanity check).

### 3.9 Resource allocation

- **Type 1 (contiguous)** allocation is mandatory: each grant is a contiguous range
  `[rb_start, rb_start + rb_len)` inside the BWP. The RIV encoding (Appendix A.4) must be
  implemented and tested, even though the trace stores start and length.
- Type 0 (RBG bitmap, Appendix A.3) is a stretch goal.
- In each slot and cell: at most one grant per UE, grants never overlap, and at most
  `max_ues_per_slot` grants.

### 3.10 Transport block size

TBS is computed per **TS 38.214 §5.1.3.2** with `N_symb_sh = 12`, `N_DMRS_PRB = 12`,
`N_oh_PRB = 0`, MCS table 2 (256QAM, Appendix A.2) and `v ∈ {1, 2}` layers. Golden values are in
Appendix A.5. Every TBS is a multiple of 8, so the TB size in bytes is `TBS / 8`. The largest TB
(273 PRB, MCS 27, 2 layers) is 67 597 bytes, which is **more than 65 535**.

### 3.11 MAC PDU (DL-SCH)

NR format (TS 38.321 §6.1.2): each MAC subPDU is a subheader followed by its payload.

```
MAC SDU, 8-bit L  (F=0):  | R(1)=0 | F(1)=0 | LCID(6) | L(8)       |  → 2-byte subheader
MAC SDU, 16-bit L (F=1):  | R(1)=0 | F(1)=1 | LCID(6) | L(16, BE)  |  → 3-byte subheader
Fixed-size MAC CE:        | R(1)=0 | R(1)=0 | LCID(6) |              → 1-byte subheader
Padding:                  | R(1)=0 | R(1)=0 | LCID(6)=63 | then zero or more padding bytes
```

LCIDs used by LEAP. These are modelled on TS 38.321 Table 6.2.1-1; checking them against the
spec is part of M03.

| LCID | Meaning | Payload size |
|---|---|---|
| 1..32 | Logical channel (MAC SDU) | L |
| 58 | SCell Activation/Deactivation (1 octet): `C7 C6 C5 C4 C3 C2 C1 R` | 1 |
| 60 | DRX Command | 0 |
| 61 | Timing Advance Command: `TAG-ID(2) TA(6)` | 1 |
| 62 | UE Contention Resolution Identity | 6 |
| 63 | Padding | rest of TB |

Rules:

- MAC CEs come first, then SDUs, then padding.
- The PDU fills the TB **exactly** (`TBS/8` bytes). If at least 1 byte is left over, it starts
  with a padding subheader followed by zeros.
- Use the 16-bit L form if and only if `L > 255`.
- The scheduler only *emits* LCID 58. The codec must *parse* all of the above, and the parser must
  reject (not crash on) everything else.

### 3.12 Carrier Aggregation procedures

- SCells are configured deactivated. Only the PCell is schedulable at first.
- **Activation:** the gNB sends an SCell Activation/Deactivation MAC CE on any active serving cell.
  When that TB is ACKed (an ACK reported in slot `f`), the SCell becomes schedulable from slot
  `f + 6`. If the TB finally fails, nothing happens and the gNB may retry. A retransmitted TB
  carries the CE again, because it is the same TB.
- **Deactivation:** sent the same way. The gNB stops scheduling *new* TBs on the SCell from the
  slot in which it sends the CE. Pending retransmissions on that SCell are dropped and counted.
- **Trigger policy:** activate configured SCells when the UE's total buffered bytes exceed
  `scell_activation_threshold_bytes` (default 50 000). Deactivate an SCell after
  `scell_inactivity_slots` (default 200) during which the UE's buffer stayed below 10% of that
  threshold.
- **The core CA problem:** a UE has **one** set of DL buffers but may be scheduled on up to 4
  cells **in the same slot**. Each cell is scheduled with its own channel state, MCS and
  competition. The bytes taken from a UE's buffer in one slot, summed across all its cells, must
  never exceed what is buffered. Wasting a cell's grant on padding because another cell already
  took the bytes counts against you as a KPI ("CA padding waste"). How cells coordinate is a
  central design decision of this project (M06, M07).

### 3.13 Scheduling policies

All policies prioritize retransmissions and SRB data first. Then:

| Policy | Metric for new data |
|---|---|
| `rr` | Round-robin over UEs with data |
| `maxci` | Highest instantaneous rate (bits per PRB at the selected MCS) |
| `pf` | `r_inst^α / max(R_avg, ε)^β`, with `R_avg` an EWMA of served bits per slot (time constant `T`, default 100 slots). α=β=1 by default. |

- **CA-aware PF** is required: for a CA UE, `R_avg` is the UE's aggregate throughput across all
  its cells. (Why? Answer it in your M06 ADR.)
- A policy decides *which UEs* get *how many PRBs* in a cell and slot. The engine owns HARQ,
  link adaptation, PDU building and every invariant. **The engine validates every decision a
  policy returns**, because plugins are not trusted to be correct (§5, NFR-7).

### 3.14 Traffic

Traffic models, for each (UE, LC):

| Model | Parameters | Behavior |
|---|---|---|
| `full_buffer()` | | The LC always holds at least 1 MB. It is topped up every slot. |
| `cbr(rate_mbps, sdu_bytes)` | | Constant inter-arrival |
| `poisson(rate_mbps, sdu_bytes)` | | Exponential inter-arrival |
| `ftp3(file_bytes, mean_reading_ms)` | | A file arrives as 1500-byte SDUs, then an exponential reading time |

In virtual-time mode a built-in generator produces arrivals at slot granularity, deterministically.
In real-time mode `leap-trafficgen` uses the same models and sends the SDUs over UDP (Appendix B.1).

**SDU payload format.** It is used for end-to-end integrity checking:

```
offset   size   field
0        2      rnti        (big-endian)
2        1      lcid
3        1      flags       (0)
4        4      sdu_seq     (big-endian; per (rnti, lcid), starts at 0, +1 per SDU)
8        N−12   pattern     byte i = (sdu_seq · 131 + i) mod 256
N−4      4      crc32c      CRC-32C (Castagnoli) over bytes [0, N−4), big-endian
```

The **UE emulator** reassembles SDUs from MAC/RLC-lite PDUs and checks the following for every SDU:
the CRC, the rnti/lcid fields, and that `sdu_seq` is never duplicated. Losses (residual HARQ
failures, buffer drops) are allowed and counted. Reordering is allowed. **Corruption or
duplication is a bug**: it emits an `E` trace record (§8) and fails every test. This is your most
powerful correctness oracle. Any memory corruption, use-after-free, or race on buffers will show up
here.

### 3.15 Out of scope

Uplink, RACH, paging, DRX, BWP switching, beam management, MIMO rank adaptation, RLC AM, PDCP,
real PHY processing, and CCE-level PDCCH allocation (the last is a stretch goal in M12).

---

## 4. Functional requirements

| ID | Requirement |
|---|---|
| **FR-1** | **Config.** Load a LEAP-conf file (Appendix D) at startup. Validate everything and report **all** errors (up to 20) as `file:line:col: error: message`. Refuse to start on any error. |
| **FR-2** | **Ingress.** Receive UDP datagrams (Appendix B.1). Drop malformed datagrams, unknown RNTIs and over-limit SDUs, and count each by reason. Enqueue valid SDUs to the UE's LC buffer. |
| **FR-3** | **Slot processing.** For every slot and cell: apply HARQ feedback and CQI that are due, run the policy, validate its decision, update HARQ and link adaptation, build TBs, and hand them to the PHY emulator. |
| **FR-4** | **PHY/UE emulator.** Decide ACK/NACK (§3.7), deliver feedback at `n+K1`, deliver CQI, parse every TB (MAC + RLC-lite), reassemble SDUs, verify integrity, and apply MAC CEs to the UE-side state. |
| **FR-5** | **HARQ** per §3.6. |
| **FR-6** | **CA** per §3.12. |
| **FR-7** | **Policies.** `rr`, `pf`, `maxci` as plugins behind a stable ABI. A policy can be switched per cell at runtime and takes effect at a slot boundary, with no slot missed or double-scheduled. |
| **FR-8** | **Control plane** via `leapctl` over a Unix domain socket (Appendix B.3): UE add/del/reconf, policy switch, stats, config reload, shutdown. A rejected request changes **nothing** (strong guarantee). |
| **FR-9** | **Telemetry.** Publish KPIs (Appendix E) in POSIX shared memory at ≥ 10 Hz. `leap-top` displays them and can attach, detach or crash at any time without affecting `leapd`. |
| **FR-10** | **Trace.** Optionally write every scheduling event as a canonical trace (§8). |
| **FR-11** | **Modes.** `--virtual-time --slots N`: run as fast as possible with built-in traffic. `--realtime`: a wall-clock slot tick with UDP ingress. |
| **FR-12** | **Record and replay.** In real-time mode `--record` logs every nondeterministic input (SDU arrivals, control commands, late slots) stamped with the slot at which it took effect. `leap-replay` re-runs it in virtual time and reproduces the session's trace bit-for-bit. |
| **FR-13** | **Graceful shutdown** on SIGINT/SIGTERM or `leapctl shutdown`: finish the current slot, flush the trace and telemetry, join every thread, release every resource, and exit 0 within 100 ms. |

---

## 5. Non-functional requirements

Measure everything on *your* machine. Report the CPU model, core count, frequency governor, kernel
version and compiler version with every number.

| ID | Requirement |
|---|---|
| **NFR-1 Determinism** | In virtual-time mode, the trace's SHA-256 is identical across runs and across `--threads 1, 2, 4, 8` for the `ci` and `reference` profiles. The same binary and flags are required; determinism across different compilers or flags is not. |
| **NFR-2 Virtual-time throughput** | `reference` profile, 50 000 slots, `--threads 4`, integrity checking on: **≥ 2× faster than real time** (≤ 12.5 s wall). Distinction: ≥ 5×. |
| **NFR-3 Real-time latency** | `reference` profile, real time, built-in traffic, 10 minutes. Per-cell slot processing time is p99 ≤ 100 µs, p99.9 ≤ 150 µs and **p99.99 ≤ 250 µs** (the budget). Late slots ≤ 10 per million cell-slots. Distinction: max ≤ 250 µs with isolated cores. |
| **NFR-4 Zero allocation** | **No** heap allocation (`operator new`, `malloc`) on any slot-path thread after warm-up (the first 1000 slots). Proven by an instrumented test build. |
| **NFR-5 Bounded memory** | All capacity is pre-sized from config at startup. RSS stays flat (±1%) over a 1-hour run. Document the formula for expected RSS. |
| **NFR-6 Safety** | The full test suite and a 10-minute soak pass under ASan+UBSan and under TSan. Each fuzzer (MAC PDU decoder, RLC-lite reassembly, UDP ingress parser, config parser, control-protocol parser) runs ≥ 10 minutes clean. A short run under valgrind memcheck is clean. |
| **NFR-7 Robustness** | No external input (UDP, control socket, config file, a plugin's return values) can crash `leapd`, corrupt its state, or make it allocate without bound. Plugins are trusted not to be malicious, but **not** trusted to be correct. |
| **NFR-8 Ingress capacity** | Sustain ≥ 500 000 SDUs/s over loopback with no kernel-side drops while meeting NFR-3. |
| **NFR-9 Portability** | Linux x86-64. Builds warning-free (`-Werror`) with GCC ≥ 13 and Clang ≥ 17. Concurrency correctness must follow from the C++ memory model, not from x86's strong ordering. (Extra credit: run the test suite on ARM64.) |
| **NFR-10 Quality** | clang-tidy clean with your chosen, documented check set. ≥ 80% line coverage of `libleap_core`. Every public header documented. |

---

## 6. Engineering constraints (house rules)

These are deliberate constraints. They exist to make you learn, and to mirror real low-latency
shops.

1. **Language:** C++20. C++23 library features are allowed where both GCC 13 and Clang 17 (with
   their default standard libraries) support them, e.g. `std::expected`.
2. **Third-party code:** only GoogleTest, Google Benchmark, and optionally `{fmt}` up to M07 (from
   M08 your own logger replaces it). No Boost, folly, Abseil, moodycamel, spdlog or JSON libraries
   in `leapd`. You build the queues, pools, allocators, parsers, histograms and logger. Python is
   fine for offline plotting scripts.
3. **Ownership:** no owning raw pointers. No `new`/`delete` outside the memory toolkit's internals.
   No `std::shared_ptr` on the slot path without a written justification.
4. **Errors:** the data path (slot processing, ingress, emulator) is `noexcept` and reports errors
   through values (`std::expected` or your own). The control plane and config loading may throw.
   No exception ever crosses a thread boundary or a plugin's C ABI.
5. **Concurrency:** no lock is held across a slot boundary on the slot path. No blocking syscall
   on a slot worker in real-time mode. Every thread is named, joined and never detached. Every
   `std::memory_order` weaker than `seq_cst` carries a comment naming the release/acquire pair it
   relies on.
6. **Casts:** every `reinterpret_cast`, `const_cast`, C-style cast, `NOLINT` and `-fno-*` flag
   carries a justification comment.
7. **Globals:** none that are mutable, except the allocation tracker, the logger sink and the
   signal/stop flag, and each must be justified.
8. **Numbers or it didn't happen:** every performance claim needs a benchmark or measurement and
   the exact command to reproduce it.
9. **Warnings are errors** in CI, and CI runs the sanitizer builds from M00 onward.

---

## 7. Command-line interface

```
leapd --config FILE (--virtual-time --slots N | --realtime) [--threads N] [--trace FILE]
      [--ingress udp://ADDR:PORT] [--control PATH] [--shm NAME] [--record FILE]
      [--builtin-traffic] [--log-level LEVEL]
leap-trafficgen --config FILE --target udp://ADDR:PORT [--duration SECONDS] [--rate-scale X]
leapctl [--control PATH] COMMAND...
leap-top [--shm NAME]
leap-verify TRACE [--config FILE]
leap-replay --record FILE --config FILE --trace OUT
```

Exit codes: 0 means success, 1 a usage or config error, 2 a runtime failure, and 3 a conformance
violation (`leap-verify`).

---

## 8. Trace format v1 and conformance rules

The trace is the contract between `leapd`, `leap-verify` and the reviewer. It is UTF-8 text with
one record per line and space-separated `key=value` fields in exactly the order shown. RNTIs are
4-digit lowercase hex without a prefix. Absolute slot indices are decimal.

```
LEAP-TRACE 1
H seed=<u64> k1=<n> slots=<n> cells=<n>
C c=<cell> prb=<n> layers=<n> maxue=<n> grp=<n>
U s=<slot> r=<rnti> op=add pc=<cell> sc=<c,c,...|->  ly=<n>
U s=<slot> r=<rnti> op=del
F s=<slot> c=<cell> r=<rnti> h=<harq> ack=<0|1>
A s=<slot> c=<cell> r=<rnti> on=<0|1>
D s=<slot> c=<cell> r=<rnti> h=<harq> ndi=<0|1> rv=<0|2|3|1> tx=<1..4> mcs=<0..27> l=<1|2> rb=<start>:<len> tbs=<bits> ce=<-|A:<hex2>>
L s=<slot> c=<cell>
E s=<slot> r=<rnti> lcid=<n> what=<word>
```

| Record | Meaning |
|---|---|
| `H`, `C` | Header and cell configuration, once each, before any slot records |
| `U` | A UE was added or removed, effective at slot `s` (`s=0` for UEs in the config) |
| `F` | HARQ feedback reported in slot `s` |
| `A` | An SCell's schedulability changed at the gNB, effective from slot `s` |
| `D` | Downlink grant (DCI + TB) transmitted in slot `s`. `ce=A:xx` means the TB carries an SCell Activation CE with octet `xx` |
| `L` | Real-time only: slot `s` on cell `c` missed its deadline and nothing was transmitted |
| `E` | UE-side integrity error. **Must never appear.** |

**Canonical order:** records are sorted by slot. Within a slot they are sorted by type in the order
`U F A D L E`, then by `c`, then `r`, then `h`. Because the order is canonical, determinism can be
checked with `sha256sum`.

**Conformance rules** (checked by `leap-verify`; any violation is a Blocker):

| # | Rule |
|---|---|
| C1 | Every `D` has `0 ≤ start`, `len ≥ 1` and `start + len ≤ prb(c)`. The `D`s of one `(s, c)` never overlap. |
| C2 | At most `maxue(c)` `D`s per `(s, c)`. At most one `D` per `(s, c, r)`. |
| C3 | `tbs == TBS(mcs, len, l)` per §3.10, and `l ≤ min(layers(c), ly(r))`. |
| C4 | `r` exists at `s`, and `c` is a serving cell of `r`. If `c` is an SCell of `r`, the most recent `A` for `(c, r)` at or before `s` has `on=1`. |
| C5 | For `tx=1`: `ndi` differs from the previous `D` on `(c, r, h)`, if there is one. The previous TB on that process is *finished*: it was ACKed, or reached `tx=4` with a NACK, or was dropped by deactivation or UE removal. And `s ≥` (the slot of that TB's last `F`) + 1. |
| C6 | For `tx=k>1`: the previous `D` on `(c, r, h)` has `tx=k−1`, the same `ndi`, `mcs`, `len`, `l` and `tbs`, and the same `ce`. Its `F` had `ack=0`, and `s ≥ F.s + 1`. |
| C7 | `rv` matches `tx` (1→0, 2→2, 3→3, 4→1). |
| C8 | Every `D` at slot `s` has exactly one `F` at `s + K1` on the same `(c, r, h)`, unless the run ended first or the UE was removed. |
| C9 | `A on=1` for `(c, r)` at slot `s` requires an ACKed `D` for `r` carrying `ce=A:xx` with bit `C_i` set, whose `F` is at slot `s − 6`. Here `i` is `c`'s SCellIndex for `r`, its 1-based position in the `sc` list of `r`'s `U` record. `A on=0` is at the slot of the first transmission of the `D` carrying the CE with `C_i` cleared. |
| C10 | No `E` records. |
| C11 | Over the run, each cell's first-transmission BLER (NACKs on `tx=1` divided by `tx=1` count) is 10% ± 2% once the run has ≥ 10 000 `tx=1` on that cell. (A model check, so a Major, not a Blocker.) |

You will write `leap-verify` yourself (M05). The reviewer keeps an independent implementation and
will run it on your traces.

---

## Appendix A: Tables and golden values

### A.1 Transmission bandwidth configuration N_RB (TS 38.101-1 Table 5.3.2-1, SCS 30 kHz)

| MHz | 10 | 15 | 20 | 25 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N_PRB | 24 | 38 | 51 | 65 | 78 | 106 | 133 | 162 | 189 | 217 | 245 | 273 |

### A.2 MCS index table 2 for PDSCH (TS 38.214 Table 5.1.3.1-2)

| MCS | Qm | R×1024 | | MCS | Qm | R×1024 | | MCS | Qm | R×1024 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2 | 120 | | 10 | 4 | 658 | | 20 | 8 | 682.5 |
| 1 | 2 | 193 | | 11 | 6 | 466 | | 21 | 8 | 711 |
| 2 | 2 | 308 | | 12 | 6 | 517 | | 22 | 8 | 754 |
| 3 | 2 | 449 | | 13 | 6 | 567 | | 23 | 8 | 797 |
| 4 | 2 | 602 | | 14 | 6 | 616 | | 24 | 8 | 841 |
| 5 | 4 | 378 | | 15 | 6 | 666 | | 25 | 8 | 885 |
| 6 | 4 | 434 | | 16 | 6 | 719 | | 26 | 8 | 916.5 |
| 7 | 4 | 490 | | 17 | 6 | 772 | | 27 | 8 | 948 |
| 8 | 4 | 553 | | 18 | 6 | 822 | | 28–31 | — | reserved |
| 9 | 4 | 616 | | 19 | 6 | 873 | | | | |

Note the two non-integer code rates. Choosing how to represent them exactly at compile time is
part of M01.

### A.3 Nominal RBG size P (TS 38.214 Table 5.1.2.2.1-1, configuration 1), for the Type 0 stretch goal

| BWP size | 1–36 | 37–72 | 73–144 | 145–275 |
|---|---|---|---|---|
| P | 2 | 4 | 8 | 16 |

### A.4 RIV for Type 1 allocation (TS 38.214 §5.1.2.2.2)

```
if (L − 1) ≤ ⌊N/2⌋:  RIV = N·(L − 1) + start
else:                RIV = N·(N − L + 1) + (N − 1 − start)
```

| N | start | L | RIV |
|---|---|---|---|
| 273 | 0 | 273 | 545 |
| 273 | 10 | 20 | 5197 |
| 273 | 100 | 150 | 34024 |
| 273 | 272 | 1 | 272 |
| 106 | 0 | 53 | 5512 |
| 106 | 0 | 54 | 5618 |
| 51 | 25 | 26 | 1300 |

### A.5 TBS golden values (`N_symb=12`, `N_DMRS=12`, `N_oh=0`, MCS table 2)

| MCS | PRBs | Layers | TBS (bits) |
|---|---|---|---|
| 0 | 1 | 1 | 24 |
| 0 | 4 | 1 | 120 |
| 1 | 273 | 1 | 13576 |
| 4 | 10 | 1 | 1608 |
| 5 | 273 | 1 | 53288 |
| 9 | 25 | 1 | 7936 |
| 10 | 51 | 1 | 17424 |
| 13 | 17 | 2 | 14856 |
| 16 | 51 | 1 | 28168 |
| 19 | 106 | 1 | 71688 |
| 20 | 1 | 1 | 704 |
| 20 | 106 | 2 | 147576 |
| 24 | 100 | 1 | 86040 |
| 26 | 8 | 1 | 7552 |
| 27 | 1 | 1 | 984 |
| 27 | 51 | 1 | 50184 |
| 27 | 273 | 1 | 270576 |
| 27 | 273 | 2 | 540776 |

These come from the reviewer's independent implementation. If yours disagrees, one of you is
wrong: prove which, citing the spec text.

---

## Appendix B: Wire formats

### B.1 UDP traffic datagram (`leap-trafficgen` → `leapd`)

All multi-byte fields are big-endian.

```
offset  size  field
0       4     magic      0x4C454150 ("LEAP")
4       1     version    1
5       1     count      number of SDU records, 1..32
6       2     reserved   0
8       ...   count × { length(2) | SDU bytes (length) }   SDU format per §3.14
```

A datagram is valid only if every length is in 16..9000 and the records exactly fill the datagram.
For each record, the SDU header's `rnti` and `lcid` select the destination. Ingress validates
framing and header fields only. The CRC is checked end to end by the UE emulator.

### B.2 Shared-memory telemetry

The layout is **yours to design**, under these requirements:

- It is a single named POSIX shm object of fixed size, with a versioned header (magic, layout
  version, `leapd` instance id or epoch, size).
- Every type in it is standard-layout and trivially copyable, and every offset and size is
  `static_assert`ed.
- The writer never blocks and never waits for readers. A reader never blocks the writer and always
  gets an internally consistent snapshot (or detects that it did not, and retries).
- A reader detects a `leapd` restart. `leap-top` can be `kill -9`ed at any time with no effect on
  `leapd`.

### B.3 Control protocol (`leapctl` ↔ `leapd`)

The protocol is line-based text over a Unix stream socket. One request line gets exactly one
response line. Requests are at most 4096 bytes.

```
ue add <rnti> pcell=<c> [scells=<c,c,..>] [layers=<n>] [sinr=<dB>] [lc=<lcid>:<prio>[:<traffic>]]...
ue del <rnti>
ue reconf <rnti> [scells=<c,..>|-] [layers=<n>] [lc=<lcid>:<prio>[:<traffic>]]...
ue show <rnti>
cell policy <cell> <name>
cell show <cell>
stats
config reload <path>
shutdown
```

Responses are `OK <slot> [detail]`, where `<slot>` is the slot at which the change took effect, or
`ERR <code> <message>`. `leapd` must serve at least 8 concurrent clients. A slow or stalled client
must never delay slot processing or the other clients.

---

## Appendix C: Load profiles

Provided in [`../configs/`](../configs/):

| Profile | Cells | UEs | Use |
|---|---|---|---|
| `tiny.conf` | 1 × 20 MHz | 4 | Unit/integration tests, debugging |
| `ci.conf` | 2 × 40 MHz (one CA group) | 64 | CI end-to-end, determinism (run 50 000 slots, more than 2 SFN wraps) |
| `reference.conf` | 4 × 100 MHz, 2 layers (one CA group) | 1000 | NFR measurements |
| `stress.conf` | 16 × 100 MHz (4 CA groups) | 4096 | Scale (M12) |

---

## Appendix D: LEAP-conf format

The format is INI-like, with typed values and function-call values for traffic models and
distributions. You write the parser (M03).

```ebnf
file      = { line } ;
line      = [ section | keyval ] [ comment ] NEWLINE ;
section   = "[" name "]" ;
keyval    = name "=" value ;
name      = part { "." part } ;
part      = IDENT | INT ;
value     = INT | FLOAT | STRING | BOOL | array | call ;
array     = "[" [ value { "," value } [ "," ] ] "]" ;
call      = IDENT "(" [ arg { "," arg } ] ")" ;
arg       = [ IDENT "=" ] value ;
comment   = "#" { any character except NEWLINE } ;
IDENT     = letter { letter | digit | "_" } ;       (* letter = a-z A-Z _ *)
INT       = [ "-" ] digit { digit } | "0x" hexdigit { hexdigit } ;
FLOAT     = [ "-" ] digit { digit } "." digit { digit } ;
STRING    = '"' { any character except '"' and NEWLINE } '"' ;
BOOL      = "true" | "false" ;
```

Whitespace (spaces and tabs) may appear between tokens. Semantics:

- Sections are `[gnb]`, `[cell.<id>]`, `[ue.<rnti>]` and `[ue_group.<name>]`. Keys inside a
  section may be dotted (`lc.4.priority`).
- Duplicate sections or keys, unknown keys, wrong types and out-of-range values are all errors
  with precise locations. ("Did you mean ...?" suggestions are a stretch goal.)
- Distributions, allowed where a number is expected in `ue_group`: `uniform(a, b)`.
- Weighted choice, allowed for any value in `ue_group`:
  `weighted([w1, v1], [w2, v2], ...)`. The weights must sum to 1 ± 1e-9.
- **UE group expansion is deterministic.** UE `i` of group `g` gets RNTI `rnti_start + i`, and
  every random choice for it is keyed by `(seed, hash(g), i, stream=CONFIG)`. Its PCell is the
  `(i mod n)`-th cell of the group's CA group (cells sorted by id), and its SCells are the next
  `num_cells − 1` cells cyclically.
- Every key, its type, range and default is listed in [`../configs/README.md`](../configs/README.md).

---

## Appendix E: KPIs (minimum set)

| Scope | KPI |
|---|---|
| Cell | DL throughput (Mbps), PRB utilization %, grants/slot, first-tx BLER, residual BLER, retx ratio, HARQ stalls, CA padding waste (bytes), slot processing time histogram (p50/p99/p99.9/p99.99/max), late slots |
| UE | Throughput, buffered bytes per LC, head-of-line delay, mean MCS, OLLA offset, active SCells, SDUs delivered/lost |
| gNB | Ingress datagrams/SDUs per second, drops by reason, SDU end-to-end latency histogram (enqueue → UE-delivered, in slots), integrity errors (must be 0), Jain's fairness index over UE throughputs |
| Process | RSS, heap allocations on slot path (must be 0), per-thread CPU time |
