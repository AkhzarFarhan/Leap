# Preface

Most C++ books teach the language as a list of features. This one teaches it as a machine. Every feature in C++ exists because of something underneath it: a stack frame, a cache line, a linker table, a CPU that reorders your stores. Once you can see that machinery, the rules stop being trivia to memorise and become consequences you can work out for yourself.

The book is written for an engineer who already ships C or C++ in a real system and wants to move from "it works" to "I know why it works, and I know where it will break". If you have chased a crash that only happens under load, or a bug that vanished when you added a print statement, you are the intended reader.

## How the book is organised

There are six parts, and each builds on the one before it.

<figure>
<svg viewBox="0 0 440 112" aria-label="The six parts of the book, from the machine to large systems">
<rect class="bx" x="2" y="8" width="136" height="40"/><text class="c b" x="70" y="25">I · The machine</text><text class="c s" x="70" y="39">build, objects, memory</text>
<rect class="bx" x="152" y="8" width="136" height="40"/><text class="c b" x="220" y="25">II · Owning things</text><text class="c s" x="220" y="39">RAII, moves, exceptions</text>
<rect class="bx" x="302" y="8" width="136" height="40"/><text class="c b" x="370" y="25">III · Abstractions</text><text class="c s" x="370" y="39">classes, templates, STL</text>
<rect class="bx" x="2" y="66" width="136" height="40"/><text class="c b" x="70" y="83">IV · Many threads</text><text class="c s" x="70" y="97">races, atomics, memory model</text>
<rect class="bx" x="152" y="66" width="136" height="40"/><text class="c b" x="220" y="83">V · Going fast</text><text class="c s" x="220" y="97">caches, latency</text>
<rect class="bx r" x="302" y="66" width="136" height="40"/><text class="c b" x="370" y="83">VI · The craft</text><text class="c s" x="370" y="97">tools, idioms, OS, scale</text>
<line class="ar" x1="138" y1="28" x2="150" y2="28"/><line class="ar" x1="288" y1="28" x2="300" y2="28"/>
<path class="ar" d="M370,48 L370,57 L70,57 L70,64"/>
<line class="ar" x1="138" y1="86" x2="150" y2="86"/><line class="ar" x1="288" y1="86" x2="300" y2="86"/>
</svg>
<figcaption>The route through the book. Each part assumes the ones before it, but the chapters inside a part can mostly be read in any order.</figcaption>
</figure>

Part I is the foundation: how source code becomes a running process, what an object is, what a pointer really holds, and where memory comes from. Part II is about ownership, which is the single idea that separates safe C++ from unsafe C++. Part III shows how to build abstractions that cost nothing at run time. Part IV is concurrency, done properly, including the memory model that most engineers skip. Part V is performance: caches and latency. Part VI collects the working engineer's craft: debugging tools, idioms, the Linux system interface and the design of large systems.

## How to read it

Each chapter takes about 40 minutes. Read it with a pencil. Every chapter ends with five quick questions; answer them in the margin *before* you turn to the answers at the back. If you get one wrong, the section number in the question tells you where to look again. Getting a question wrong after reading is normal and useful: that is exactly the moment the idea sticks.

You do not need a computer to read this book, but every code example is complete enough to type in and run, and many of the surprises are more convincing when you see them happen on your own machine.

## Conventions

Code is C++20 unless a note says otherwise. Numbers such as latencies and sizes are typical values for a 64-bit x86 Linux machine with GCC or Clang; they are there to give you a feel for scale, not as guarantees.

Four kinds of boxes appear in the text:

<aside class="box field" markdown="1">
Analogies from radio-access software (MAC scheduling, HARQ, RLC, carrier aggregation) for readers who know that world. Skip them if you don't; the main text never depends on them.
</aside>

<aside class="box trap" markdown="1">
A mistake that compiles, often runs, and fails later. These are the bugs that reach production.
</aside>

<aside class="box rule" markdown="1">
A short guideline you can apply without rereading the chapter.
</aside>

<aside class="box deep" markdown="1">
What the compiler, library or CPU is actually doing. Interesting, and safe to skip on a first read.
</aside>
