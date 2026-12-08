# Cheat Sheets

These pages collect the tables you are most likely to want at your desk. Each refers back to the chapter that explains it.

## Special member functions (Chapters 5, 6 and 8)

What the compiler gives you, depending on what you declare yourself. "auto" means implicitly defaulted, "auto†" means defaulted but deprecated, "none" means not declared, so a move falls back to a copy.

| You declare | Default ctor | Destructor | Copy ctor | Copy `=` | Move ctor | Move `=` |
|---|---|---|---|---|---|---|
| nothing | auto | auto | auto | auto | auto | auto |
| any constructor | none | auto | auto | auto | auto | auto |
| destructor | auto | yours | auto† | auto† | none | none |
| copy constructor | none | auto | yours | auto† | none | none |
| copy assignment | auto | auto | auto† | yours | none | none |
| move constructor | none | auto | deleted | deleted | yours | none |
| move assignment | auto | auto | deleted | deleted | none | yours |

**Rule of zero:** hold resources in members that manage themselves (`std::vector`, `std::unique_ptr`, a `UniqueFd`) and declare none of the five. **Rule of five:** if you must write any one of the destructor and the copy and move operations, declare all five, using `= default` or `= delete` where the compiler's version is right. Mark move operations `noexcept`.

## Passing and returning (Chapters 3 and 6)

| Situation | Write |
|---|---|
| Read a cheap type (int, pointer, small trivial struct) | `f(T x)` |
| Read anything else | `f(const T& x)` or `f(std::span<const T>)`, `f(std::string_view)` |
| Modify the caller's object | `f(T& x)` |
| Take ownership or keep a copy | `f(T x)` and `std::move` it into place |
| Optional input | `f(const T* x)` or `f(std::optional<T>)` |
| Forward an argument unchanged | `template<class U> f(U&& x)` with `std::forward<U>(x)` |
| Return a new value | `T f()`; no `std::move` on return, copy elision does the work |
| Return "maybe nothing" | `std::optional<T>` |
| Return a value or an error | `std::expected<T, E>` (C++23) |

## Choosing a smart pointer (Chapter 5)

| Need | Use |
|---|---|
| One owner | `std::unique_ptr<T>`, from `std::make_unique` |
| Shared ownership, lifetime genuinely unknown | `std::shared_ptr<T>`, from `std::make_shared` |
| Observe a shared object without keeping it alive; break cycles | `std::weak_ptr<T>` |
| Observe without owning, lifetime guaranteed by the caller | `T&` or `T*` |
| A C resource with a cleanup function | `std::unique_ptr<T, Deleter>` |

## Choosing a container (Chapter 10)

| Need | First choice | Notes |
|---|---|---|
| A sequence | `std::vector` | the default for almost everything |
| Fixed size known at compile time | `std::array` | no heap |
| Push and pop at both ends | `std::deque` | references stay valid at the ends |
| Lookup by key, fast | `std::unordered_map` | node-based; reserve buckets |
| Lookup by key, ordered or range queries | `std::map`, or a sorted `std::vector` | sorted vector is faster if rarely modified |
| Small fixed set of keys | `std::array` or `std::vector` indexed directly | fastest of all |
| Queue between two threads | SPSC ring (Chapter 12) | bounded, lock-free |
| Priority queue | `std::priority_queue` | a heap over a vector |

## Concurrency (Chapters 11 and 12)

| Need | Use |
|---|---|
| Protect shared data | `std::mutex` with `std::scoped_lock` |
| Many readers, few writers | `std::shared_mutex` (measure first) |
| Wait for a condition | `std::condition_variable` with a predicate |
| One-shot result from another thread | `std::future` / `std::promise`, `std::async` |
| Wait for N threads | `std::latch` (once), `std::barrier` (repeated) |
| Counter or statistics | `std::atomic` with `memory_order_relaxed` |
| Publish data with a flag or index | release store, acquire load |
| Publish a whole new configuration | atomic pointer swap of an immutable snapshot |
| Not sure | a mutex |

## Build flags (Chapters 1 and 15)

| Purpose | Flags |
|---|---|
| Everyday development | `-std=c++20 -O1 -g -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror` |
| Memory and UB bugs | `-fsanitize=address,undefined -fno-omit-frame-pointer` |
| Data races | `-fsanitize=thread` (separate build) |
| Bounds-checked standard library | `-D_GLIBCXX_ASSERTIONS` (libstdc++) |
| Release | `-O2 -g` (keep symbols separately), consider `-flto` |
| Fuzzing | `-g -O1 -fsanitize=fuzzer,address` (Clang) |
| Where does compile time go? | `-ftime-trace` (Clang) |

## GDB and perf (Chapters 13 and 15)

| Command | Does |
|---|---|
| `gdb --args ./prog a b` | start the debugger with arguments |
| `bt`, `frame N`, `info locals`, `print x` | inspect the stack |
| `break f.cpp:42 if n > 3`, `watch x`, `catch throw` | stop at the right moment |
| `thread apply all bt` | every thread's stack: first step for a hang |
| `gdb ./prog core` | open a core dump |
| `perf stat -e cycles,instructions,cache-misses,branch-misses ./prog` | why is it slow? |
| `perf record -g ./prog` then `perf report` | where is it slow? |
| `strace -f -tt ./prog` | what system calls does it make? |

## Rough costs (Chapters 13 and 14)

| Event | Rough cost |
|---|---|
| L1 hit / L2 / L3 / DRAM | 1 / 4 / 15 / 90 ns |
| Branch misprediction | 15–20 cycles |
| Uncontended mutex lock and unlock | 10 ns |
| Cache line moved between cores | 50–100 ns |
| System call | 100 ns and up |
| Minor page fault | 1–2 µs |
| Waking a sleeping thread | several µs |
| Major page fault | 0.1–10 ms |
