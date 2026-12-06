# M00: Toolchain & Discipline

**Effort:** ~1 week · **Prerequisites:** none · **Drills first:** [01](../../drills/01-retx-ghosts/), [03](../../drills/03-release-hang/)

## Goal

Before writing a single line of domain code, build a repository where writing a bug is *harder*
than not writing one: modern target-based CMake, a strict warning set, sanitizer builds, tests,
benchmarks, a fuzz target skeleton and CI, all reproducible from a fresh clone with one command.

## Why it matters

Senior engineers are judged by the bugs that *never ship*. On a real product, the build system and
CI are the first line of defense. They catch at commit time what would otherwise be a 3 a.m.
field crash. Most memory and thread bugs you have chased in your career would have been one
sanitizer report away.

## Concepts you will exercise

Translation units and the compilation pipeline (preprocess → compile → assemble → link) · static
vs shared libraries · CMake targets and usage requirements (`PUBLIC`/`PRIVATE`/`INTERFACE`) ·
presets · warning flags and what each catches · how sanitizers work (shadow memory, redzones,
vector clocks) · optimization levels vs debuggability · `_GLIBCXX_ASSERTIONS` · reproducible
dependency pinning · CI matrices.

## Tasks

1. **Layout.** Choose and document a layout (e.g. `include/leap/`, `src/`, `tests/`, `bench/`,
   `fuzz/`, `tools/`, `plugins/`, `docs/adr/`, `playground/`).
2. **CMake ≥ 3.25, targets only.** No global `include_directories`, `add_definitions` or
   `CMAKE_CXX_FLAGS` edits in `CMakeLists.txt`. Create a `leap_core` static library, a
   `leap_warnings` INTERFACE target, and sanitizer options applied per target. Decide
   `CMAKE_CXX_EXTENSIONS` deliberately; it matters again in M05.
3. **`CMakePresets.json`** with at least: `debug`, `release` (optimized, with debug info),
   `asan` (ASan+UBSan, `-fno-omit-frame-pointer`, `-fno-sanitize-recover=all`, `-O1`), `tsan`,
   `coverage`. Each must work with both GCC ≥ 13 and Clang ≥ 17.
4. **Warnings.** At minimum `-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wsign-conversion
   -Wold-style-cast -Wnon-virtual-dtor -Woverloaded-virtual -Wnull-dereference -Wdouble-promotion
   -Wformat=2 -Wimplicit-fallthrough`, plus compiler-specific extras (e.g. GCC
   `-Wduplicated-cond -Wlogical-op -Wuseless-cast`). Use `-Werror` in CI. Third-party headers are
   included as `SYSTEM`.
5. **Dependencies.** Fetch GoogleTest and Google Benchmark with `FetchContent`, **pinned to a
   commit hash**.
6. **Pipeline proof.** One trivial library function with a unit test, a benchmark, and a libFuzzer
   target (Clang preset), so the whole toolchain is exercised end to end.
7. **Static analysis and formatting.** Add `.clang-format` and a `.clang-tidy` with a
   *documented* check selection (why each family is on or off), export `compile_commands.json`,
   and add a `tools/check.sh` that runs the format check, clang-tidy and every preset's tests.
8. **CI (GitHub Actions).** A matrix of {GCC, Clang} × {asan, tsan, release} that runs the tests,
   reports coverage, and uses a build cache. CI must fail on any warning.
9. **Sanitizer playground** (`playground/`, not in `leap_core`). Write six tiny programs, each
   producing exactly one report: heap-use-after-free, stack-use-after-return, signed integer
   overflow, data race, memory leak, and uninitialized read (MSan with Clang, or valgrind). Save
   each report in `docs/notes/sanitizers.md`, with a paragraph explaining *how* that tool detects
   the bug.
10. **Build anatomy.** Compile one TU with `-save-temps`. Inspect the `.ii`, `.s` and `.o` files
    (`nm -C`, `objdump -drC`, `readelf -S`), and write a half-page note on what the compiler
    produced and what the linker had to resolve.
11. **Narrowing helper.** Add `leap::narrow<To>(from)`, a checked narrowing conversion, so that
    `-Wconversion` is satisfied with intent, never silenced.

## Acceptance gates

- [ ] Fresh clone, then **one documented command**, builds and tests a preset.
- [ ] Every preset builds and passes `ctest`, locally and in CI, with both compilers.
- [ ] Demonstrated in a throwaway PR (screenshot or log in the report): an unused variable fails
      CI, and a use-after-free in a test fails the `asan` preset.
- [ ] Sanitizer playground reports and explanations committed.
- [ ] Drill 01 and Drill 03 RCAs committed.

## Traps the reviewer will probe

- Sanitizer flags on the compile line but missing from the link line.
- `-Werror` leaking to consumers of your targets, or being applied to third-party code.
- Sanitizer builds at `-O0` (some bugs hide) or `-O2` (some reports get confusing). Why `-O1`?
- ASan and TSan in one binary. Can you? Why not?
- `FetchContent` without a pinned hash. A CI that is green today and red tomorrow with no change
  of yours.
- Disabling `-Wconversion` because it is "noisy".

## Defend your design

1. Why a static library for the core? When would you choose a shared one?
2. What does `-fno-sanitize-recover=all` change, and why do you want it in CI but maybe not locally?
3. What does `-D_GLIBCXX_ASSERTIONS` check? How is it different from `-D_GLIBCXX_DEBUG`, and why
   does the latter break ABI?
4. What is in `compile_commands.json`, and which tools consume it?
5. Which clang-tidy checks did you turn *off*, and why?

## Stretch (Distinction)

- A `_GLIBCXX_DEBUG` (checked iterators) preset, with a note on its ABI implications.
- An MSan preset with an instrumented libc++. It is painful, so document the attempt.
- Reproducible builds: two builds produce identical binaries (`-ffile-prefix-map`,
  `SOURCE_DATE_EPOCH`).
- Compile-time profiling: find your slowest TU with Clang `-ftime-trace` and speed it up.

## Reading

- Craig Scott, *Professional CMake: A Practical Guide*: targets, usage requirements, presets.
- Daniel Pfeifer, "Effective CMake" (C++Now 2017).
- Google sanitizers wiki: `github.com/google/sanitizers/wiki` (AddressSanitizer, ThreadSanitizer
  algorithm pages).
- Ian Lance Taylor's 20-part "Linkers" blog series, parts 1 to 5 for now.
- cppreference: *Translation phases*, *Definitions and ODR*.
