# LEAP-conf key reference

Grammar: [PROBLEM.md, Appendix D](../docs/PROBLEM.md#appendix-d-leap-conf-format). Every key not
listed here is an error. "dist" means the value may also be `uniform(a, b)` (numbers only) or
`weighted([w, v], ...)`; distributions are only allowed inside `[ue_group.*]`.

## `[gnb]`

| Key | Type | Range | Default |
|---|---|---|---|
| `seed` | int | 0..2^64−1 | 1 |
| `max_ues` | int | 1..4096 | 4096 (pre-sizes UE storage) |
| `sdu_pool_mb` | int | 1..65536 | 256 (total DL buffer memory; drops with reason `pool_exhausted` when full) |
| `k1` | int | 1..8 | 4 |
| `cqi_period` | int | 1..80 | 10 |
| `cqi_delay` | int | 1..16 | 4 |
| `slot_budget_us` | int | 50..500 | 250 |
| `bler_target` | float | (0, 0.5) | 0.1 |
| `olla_step_down_db` | float | (0, 5] | 0.5 |
| `olla_min_db`, `olla_max_db` | float | [−20, 20] | −10, 5 |
| `scell_activation_threshold_bytes` | int | ≥ 0 | 50000 |
| `scell_inactivity_slots` | int | ≥ 1 | 200 |
| `pf_alpha`, `pf_beta` | float | [0, 4] | 1.0, 1.0 |
| `pf_time_constant_slots` | int | 1..10000 | 100 |
| `channel_rho` | float | [0, 1) | 0.995 |
| `channel_sigma_db` | float | [0, 20] | 4.0 |

## `[cell.<id>]` (id 0..15)

| Key | Type | Range | Default |
|---|---|---|---|
| `bandwidth_mhz` | int | {10,15,20,25,30,40,50,60,70,80,90,100} | required |
| `max_layers` | int | 1..2 | 1 |
| `max_ues_per_slot` | int | 1..16 | 8 |
| `ca_group` | int | 0..3 | 0 |
| `policy` | string | a loadable policy name | `"pf"` |

## `[ue.<rnti>]` (rnti 0x0001..0xFFEF)

| Key | Type | Range | Default |
|---|---|---|---|
| `pcell` | int | a defined cell | required |
| `scells` | array of int | ≤ 3 cells, distinct, same CA group as PCell, ≠ PCell | `[]` |
| `max_layers` | int | 1..2 | 1 |
| `mean_sinr_db` | float, or array of float (one per serving cell: PCell first, then SCells) | [−10, 40] | 10.0 |
| `lc.<lcid>.priority` | int | 1..16 | SRB1: 1, SRB2: 2, DRB: 8 |
| `lc.<lcid>.traffic` | call | `full_buffer()`, `cbr(rate_mbps, sdu_bytes)`, `poisson(rate_mbps, sdu_bytes)`, `ftp3(file_bytes, mean_reading_ms)` | none |
| `lc.<lcid>.buffer_limit_bytes` | int | 1..64000000 | 1000000 |

LCIDs allowed: 1, 2, 4, 5, 6, 7. LC 1 (SRB1) always exists. Any other LC exists only if at least
one of its keys appears. Traffic call arguments must be named, and `sdu_bytes` must be in 16..9000.

## `[ue_group.<name>]`

| Key | Type | Range | Default |
|---|---|---|---|
| `count` | int | 1..4096 | required |
| `rnti_start` | int | the whole range must be valid and must not overlap other UEs | required |
| `ca_group` | int | 0..3, must contain at least one cell | 0 |
| `num_cells` | int / dist | 1..min(4, cells in CA group) | 1 |
| `max_layers` | int / dist | 1..2 | 1 |
| `mean_sinr_db` | float / dist | [−10, 40]; sampled independently per (UE, serving cell) | 10.0 |
| `lc.<lcid>.*` | as for `[ue.*]` | `traffic` may be `weighted(...)` | |

## Real-time mode note

Over UDP, `leap-trafficgen` cannot see buffer state, so `full_buffer()` is sent as
`cbr(rate_mbps = 40, sdu_bytes = 1400)`.
