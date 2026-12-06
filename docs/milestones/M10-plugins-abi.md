# M10: Plugins, Linking & ABI

**Effort:** ~2 weeks · **Prerequisites:** M09 · **Drills first:** [06](../../drills/06-crash-before-main/), [08](../../drills/08-hot-reload-crash/), [11](../../drills/11-flag-day/)

## Goal

Ship the scheduling policies as runtime-loadable shared libraries behind a **stable, versioned
ABI**, and hot-swap them under load with provably safe unloading.

## Why it matters

Most C++ engineers can't explain what happens between `g++ -c` and a running process, and that
gap is where the hardest field bugs live: ODR violations, init-order crashes, ABI breaks after a
"harmless" upgrade, unload races. Telecom equipment is full of plugins and shared libraries, and
this milestone makes the machinery visible.

## Concepts you will exercise

The full compile/link/load pipeline · ELF (sections, symbols, relocations, PLT/GOT) · static vs
dynamic linking · symbol visibility (`-fvisibility=hidden`, attributes, version scripts) ·
SONAME, rpath and `$ORIGIN` · `dlopen`/`dlsym`/`dlclose` semantics (`RTLD_LOCAL`/`GLOBAL`,
NODELETE, `STB_GNU_UNIQUE`) · C ABI vs C++ ABI (mangling, vtable layout, the libstdc++ dual ABI) ·
the ODR · PIMPL and ABI stability · exceptions and RTTI across shared-object boundaries · static
initialization order · inline namespaces for ABI versioning · versioned interfaces (size fields,
function tables) · safe memory reclamation (epoch-based, RCU, hazard pointers).

## Tasks

1. **Policy ABI v1, in C** (the header must compile as C):
   - A versioned function table, e.g. `struct leap_policy_api_v1 { uint32_t struct_size;
     uint32_t abi_version; create; destroy; schedule; name; ... }`.
   - Plain-C, fixed-width, explicitly padded data for the candidate view and the decisions, with
     `static_assert`s on every offset and size.
   - Caller-provided buffers, and no allocation or ownership crosses the boundary.
   - No exception crosses the boundary: provide a plugin-side helper that catches everything.
2. **C++ convenience layers:** a header-only base for plugin authors (derive and export with one
   macro), and for the host a `PluginLibrary` + `PolicyHandle` with correct destruction order
   (see Drill 08).
3. **Port `rr`, `pf` and `maxci` to plugins**, built with `-fvisibility=hidden`. `nm -D
   --defined-only` must show only the entry point.
4. **Hot swap.** `leapctl cell policy 2 maxci` triggers this sequence:
   1. Load the library off the slot path.
   2. Validate it (ABI version, struct size, a smoke test on synthetic candidates).
   3. Swap it in at a slot boundary.
   4. Destroy the old instance and unload its library only when **no worker can still be
      executing it**. Implement epoch-based reclamation (workers announce quiescence at slot
      boundaries) or an equivalent you can prove.
5. **PIMPL'd public engine API** (`leap::Engine`), used by tools such as `leap-replay`. Demonstrate
   ABI stability: add a private member, rebuild only a *shared* variant of the core, and an old
   prebuilt tool still runs correctly.
6. **ABI check in CI:** dump the exported symbols of the plugins and the shared core, and diff them
   against a committed baseline (or use `abidiff` from libabigail).
7. **Bad-plugin matrix:** wrong `abi_version`, wrong `struct_size`, a missing symbol, a plugin that
   throws, and one that returns overlapping PRBs. Each must be rejected or contained with a clear
   error, and the cell keeps running on its old policy.

## Acceptance gates

- [ ] Hot-swap stress: a swap every 10 slots for 100 000 slots, clean under TSan and ASan, and
      deterministic in virtual time (the swaps are recorded control inputs).
- [ ] The exported-symbol baseline check runs in CI.
- [ ] The bad-plugin matrix passes.
- [ ] "Anatomy of a plugin call": a short note, with `objdump`/`gdb` evidence, of exactly how
      control gets from the engine's call site into plugin code.
- [ ] Drill 06, 08 and 11 RCAs committed.

## Traps the reviewer will probe

- `dlclose` while another thread is inside the plugin, or still holds a pointer into its
  code or vtable.
- An exception unwinding through C frames.
- `std::string` or `std::vector` in a plugin interface, built with a different `libstdc++` or
  `_GLIBCXX_USE_CXX11_ABI`.
- `-fvisibility=hidden` hiding typeinfo that `dynamic_cast` or `catch` needs across the boundary.
- `RTLD_GLOBAL` symbol interposition between two plugins.
- Static constructors and destructors inside plugins, and their order relative to `dlclose`.
- Compiler-dependent struct padding in a "C" interface.

## Defend your design

1. Why a C ABI instead of an abstract C++ class? What exactly did you give up?
2. Walk through a hot swap. At what instant is the old library unmapped, and why is that provably
   safe?
3. How will you introduce ABI v2 without breaking v1 plugins?
4. What does `-fvisibility=hidden` buy you in size, load time, interposition and optimization?
5. When is PIMPL worth its allocation and indirection? What is "fast PIMPL", and what does it cost?

## Stretch (Distinction)

- Symbol versioning with a linker version script.
- An `-flto -Wodr` CI preset that catches ODR violations at build time (Drill 11 at scale).
- A crash-isolated plugin host: the policy runs in a separate process connected by shared-memory
  SPSC rings. Measure the latency cost.

## Reading

- Ulrich Drepper, "How To Write Shared Libraries" (2011). Essential.
- John R. Levine, *Linkers and Loaders*, and Ian Lance Taylor's linker series (all 20 parts).
- The Itanium C++ ABI specification: skim the vtable and mangling sections.
- Paul McKenney, "What is RCU, Fundamentally?" (LWN), and Keir Fraser, *Practical lock-freedom*
  (epoch-based reclamation).
- P2530 (hazard pointers) and P2545 (RCU), both adopted for C++26.
