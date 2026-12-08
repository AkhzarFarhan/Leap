# Further Reading

This book is a map. These are the places to go when you want the whole territory. The list is short on purpose: each entry is one that experienced C++ engineers return to.

## The language

- **Bjarne Stroustrup, *A Tour of C++*, 3rd edition (2022).** The whole of modern C++ in about 300 pages, by its designer. The best second book after this one.
- **Scott Meyers, *Effective Modern C++* (2014).** Forty-two items on C++11 and C++14: deduction, smart pointers, moves, lambdas, concurrency. Still the clearest explanation of why the rules are what they are.
- **Nicolai Josuttis, *C++ Move Semantics: The Complete Guide* (2020)** and ***C++20: The Complete Guide* (2022).** Exhaustive and precise when you need the details of one feature.
- **David Vandevoorde, Nicolai Josuttis and Douglas Gregor, *C++ Templates: The Complete Guide*, 2nd edition (2017).** The reference for everything in Chapter 9 and much more.
- **cppreference.com.** The working reference for the language and library, with notes on which standard introduced what.
- **The C++ Core Guidelines** (isocpp.github.io/CppCoreGuidelines). Rules for modern C++ by Stroustrup, Sutter and others, many of them checkable by `clang-tidy`.

## Design

- **Klaus Iglberger, *C++ Software Design* (2022).** Design principles and patterns for modern C++, including value-based type erasure and the visitor and strategy patterns of Chapter 16.
- **John Lakos, *Large-Scale C++, Volume I: Process and Architecture* (2019).** Physical design, components and levelisation (Chapter 18) from the person who named them.
- **John Levine, *Linkers and Loaders* (1999).** Old but still the clearest account of what happens between the compiler and `main` (Chapter 1).

## Concurrency

- **Anthony Williams, *C++ Concurrency in Action*, 2nd edition (2019).** The standard book on C++ threads, the memory model and lock-free structures.
- **Mara Bos, *Rust Atomics and Locks* (2023).** Despite the language, one of the clearest explanations of atomics, memory ordering and how locks are built. The memory model is the same as C++'s.
- **Paul McKenney, *Is Parallel Programming Hard, And, If So, What Can You Do About It?*** Free online, by the author of Linux's RCU. Deep on memory barriers, RCU and scalable design.
- **Herb Sutter, "atomic&lt;&gt; Weapons" (2012 talk).** Two hours on the memory model that make Chapter 12 click.
- **Jeff Preshing's blog** (preshing.com). Short, well-illustrated articles on lock-free programming and memory ordering.

## Performance and low latency

- **Ulrich Drepper, "What Every Programmer Should Know About Memory" (2007).** The classic on caches, TLBs and NUMA. Some numbers are dated; the principles aren't.
- **Denis Bakhvalov, *Performance Analysis and Tuning on Modern CPUs*.** Free online. How to measure and use hardware counters, with `perf` in practice.
- **Fedor Pikus, *The Art of Writing Efficient Programs* (2021).** Performance in C++ specifically: caches, branches, concurrency and compiler optimisations.
- **Agner Fog's optimisation manuals** (agner.org/optimize). Instruction latencies and microarchitecture details for x86, free.
- **Gil Tene, "How NOT to Measure Latency" (talk).** The source of the coordinated-omission warning in Chapter 14.
- **Brendan Gregg, *Systems Performance*, 2nd edition (2020).** Methodology and tools for performance across a whole Linux system.

## Linux and systems

- **Michael Kerrisk, *The Linux Programming Interface* (2010).** The reference for system calls, signals, processes, memory mapping and sockets. The man pages, explained.
- **The Linux man pages** (`man 2 read`, `man 7 epoll`, `man 7 signal-safety`). Precise and authoritative; section 7 has the overviews.

## Building and running systems

- **Martin Kleppmann, *Designing Data-Intensive Applications* (2017).** How large systems store, move and replicate data, and what goes wrong.
- **Betsy Beyer and others, *Site Reliability Engineering* (2016).** Free online. Overload, load shedding, monitoring and incident response from Google's practice.

## Tools to keep open

- **Compiler Explorer** (godbolt.org): see what your code compiles to, on any compiler.
- **Quick C++ Benchmark** (quick-bench.com): run a small benchmark in the browser.
- **C++ Insights** (cppinsights.io): see what the compiler generates for lambdas, range-for, structured bindings and templates.
- **CppCon and C++Now talks**, free on YouTube: search for a topic, and you'll usually find an hour by someone who works on it.
