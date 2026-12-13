# t04: Memory: Stack, Heap and Everything Between
from qhelp import make, family, build, part

def _hw1(fam, Q):
    return [
Q("void f() { int a[100000]; } called recursively deep: risk?", "Stack overflow: large automatic arrays exhaust the finite per-thread stack (crash/UB)", "Heap fragmentation", "Static initialization fiasco", "Nothing: stack grows without limit", "Large frames + deep recursion overflow the stack guard page. Move big buffers to heap/static or shrink frames.", "No heap involved for automatic arrays.", "Static init order is a pre-main global issue.", "Stack size is fixed per thread.", "medium"),
Q("int* make() { int x = 5; return &x; }", "Dangling pointer: x dies at exit; dereferencing the result is UB", "Valid heap pointer (promoted)", "Copies x to static storage", "Compile error in modern C++", "Returning address of a local is the classic dangling bug; it compiles (warning) and the value is indeterminate after return.", "No escape promotion to heap exists.", "No static copy is made.", "Compiles with warning; UB at use.", "easy"),
Q("new int[10] paired with delete (not delete[]):", "UB: mismatched deallocation (may appear to work for trivial types)", "Fine for trivial types, defined", "Compile error", "Frees only first element safely", "Array new must pair with delete[]. Mismatch is UB; for class types destructor counts/metadata differ.", "Formally UB even for trivial types.", "Compiles; runtime UB.", "delete frees the whole allocation.", "medium"),
Q("malloc(64) memory released with delete ptr (C++ delete)?", "UB: allocator mismatch; use free() for malloc memory", "Fine: delete calls free()", "Fine if trivial type", "Compile error", "malloc/free and new/delete are distinct domains; cross-pairing is UB.", "delete expects new-obtained storage.", "Triviality does not legalize mismatch.", "Compiles; UB at runtime.", "medium"),
    ]

def _hw2(fam, Q):
    return [
Q("Placement new: new (buf) Widget(args); manual duties?", "Destroy explicitly via destructor call when done; placement new allocates nothing (storage is caller's)", "delete buf frees it automatically", "Runtime frees at scope exit (RAII)", "Placement new allocates from a heap pool", "Placement new constructs in caller storage. Lifetime ends only via explicit destructor call; never delete placement storage.", "delete on placement storage is UB.", "No automatic scope cleanup for raw placement.", "No allocation occurs.", "medium"),
Q("Over-aligned alignas(64) with pre-C++17 new: risk?", "Insufficient alignment -> UB/misaligned access; C++17 aligned new guarantees it", "Always 16-byte aligned regardless", "Stack allocation instead", "Compile error for alignas(64)", "Pre-C++17 operator new guaranteed only max_align_t; C++17 aligned new handles over-aligned types.", "16 bytes insufficient for alignas(64).", "Still heap, properly aligned in C++17+.", "alignas types are legal.", "hard"),
Q("char buf[64]; strcpy(buf, 100-char string)?", "Buffer overflow corrupts stack - UB", "Truncates at 63 safely", "Extends buf on heap", "Compile error (bounds known)", "strcpy knows no capacity; overflow overwrites adjacent stack (return address etc.) - UB/exploit. Use bounded copies/containers.", "No truncation in strcpy.", "Stack arrays do not extend.", "Compiles; UB at runtime.", "medium"),
Q("p = new int; p = new int; first allocation?", "Leaked: address overwritten, unreachable, never freed", "Both freed at program exit", "First auto-freed by overwrite", "Double-free later", "Losing the only pointer leaks until process exit. RAII/smart pointers prevent this class entirely.", "No exit cleanup for raw new.", "Overwrite does not free.", "Lost address cannot be freed.", "easy"),
    ]

def _hw3(fam, Q):
    return [
Q("delete p; delete p; (double free)", "UB: corrupts heap metadata / crash", "No-op: delete tracks freed state", "Frees twice safely", "Compile error", "Second delete returns an already-free chunk to the allocator - heap corruption, UB. Null after delete if manual.", "No freed-flag check exists.", "Same chunk twice corrupts heap.", "Compiles; UB at runtime.", "medium"),
Q("Read of freed memory that prints the old value correctly?", "Still UB: lifetime ended at delete; optimizer may assume no such read", "Defined while bytes unchanged", "Safe until reuse (defined grace)", "Implementation-defined bytes", "Access after lifetime end is UB regardless of current bytes; ASan flags it. 'Works' is luck.", "Rule is lifetime-based, not byte-based.", "No grace period exists.", "UB, not impl-defined.", "medium"),
Q("new (std::nothrow) int[HUGE] on failure returns?", "nullptr - caller must check", "Throws bad_alloc anyway", "Aborts", "Returns partial array", "nothrow new returns nullptr instead of throwing. Missing null check = null deref UB.", "nothrow guarantees null return.", "No abort guaranteed.", "All-or-null allocation.", "easy"),
Q("Default (throwing) new on allocation failure does what?", "Throws std::bad_alloc (arrays: bad_array_new_length)", "Returns nullptr silently", "Aborts process immediately", "Retries with smaller size", "Default operator new throws. Uncaught it terminates; code should catch or use nothrow + check.", "Throwing is the default contract.", "No abort unless uncaught (terminate).", "No auto-shrink retry.", "easy"),
Q("Stack canary (stack protector) purpose?", "Detects buffer overflows via guard cookie checked before return (mitigation, not a fix)", "Prevents overflow by enlarging stack", "Zeroes stack on return", "Replaces sanitizers", "A cookie between buffers and saved return address trips on corruption. Mitigation only; overflow remains UB.", "Detection, not enlargement.", "No zeroing semantics.", "Complementary to ASan, not a replacement.", "medium"),
Q("Heap fragmentation effect?", "Free bytes exist but no contiguous block fits a large request (external fragmentation)", "Heap necessarily exhausted", "Stack overflow", "Memory leak by definition", "Scattered free chunks block large allocations despite free total. Pools/slabs/arenas mitigate on hot paths.", "Free total != usable block.", "Different failure mode.", "Reachable but unusable; not leaked.", "medium"),
Q("malloc(n * size) trap vs calloc?", "n*size multiplication can overflow and under-allocate; calloc zeroes and checks totals internally", "Identical semantics", "calloc never zeroes", "malloc zeroes like calloc", "Manual size multiplication overflow is a classic under-allocation/security bug. calloc zeroes and implementations guard overflow. Prefer vector/unique_ptr<T[]>.", "calloc zeroes; malloc does not.", "Zeroing is calloc's contract.", "Overflow is the trap.", "hard"),
Q("realloc(p, smaller) guarantees?", "Storage may move; contents copy min(old,new) bytes; returned pointer must be used", "Always shrinks in place, p stable", "Never moves when shrinking", "Zeroes the tail (defined)", "realloc may move even when shrinking. Old pointer invalid if moved; handle the return value.", "In-place shrink not guaranteed.", "Move is permitted by the standard.", "No zero guarantee.", "medium"),
    ]

def _hw4(fam, Q):
    return [
Q("Alloca/VLA int buf[n] with runtime n: why avoid in production?", "Stack allocation sized at runtime: large n overflows stack; lifetime tied to block; no error signal", "Heap allocated automatically", "Zero-initialized like new int[n]()", "Portable standard C++20 (VLAs are C99/C23 + extension)", "VLA/alloca bypass heap failure reporting and can blow the stack with attacker-controlled n. Prefer vector/unique_ptr.", "No heap involvement.", "VLA elements are uninitialized.", "VLA is not standard C++.", "medium"),
Q("std::pmr::memory_resource purpose vs global new?", "Pluggable allocator backend (monotonic_buffer, pool, synchronized_pool) passed to containers - allocation policy without rewriting container code", "Replaces the heap entirely with stack", "Guarantees zero fragmentation always", "Thread-local arena automatically", "pmr abstracts WHERE memory comes from (arena/pool/upstream) while containers stay unchanged - composable control for hot paths/tests.", "Arenas are one backend choice, not mandatory.", "Fragmentation depends on backend.", "Only synchronized_pool is thread-safe; default pool is not.", "hard"),
Q("Monotonic buffer resource (arena) free semantics?", "Individual frees are no-ops; memory reclaimed only by release()/reset of the whole arena", "Per-allocation free returns chunks", "Auto-reclaims on scope exit of each object", "Must be paired with delete per object", "Arenas trade fine-grained freeing for O(1) bump allocation + wholesale reset - ideal for parse-and-discard in one phase.", "Free calls are ignored by design.", "Reset is wholesale, not per-object.", "No per-object delete needed/possible.", "medium"),
Q("Pool exhaustion handling in a fixed pool: acquire when empty?", "Returns nullptr (allocators report failure) - caller must handle; never silently grows unless designed to upstream", "Automatically grows via malloc (hidden)", "Throws std::bad_alloc necessarily", "Reuses live slots (steals)", "Fixed pools fail explicitly (null/bad_alloc depending on API) so hot paths stay allocation-free and predictable. Growth-to-upstream is an explicit design choice.", "Hidden growth defeats bounded-memory goals.", "Depends on API; null is typical for raw pools.", "Live slots are never stolen.", "hard"),
Q("Alignment of malloc'd memory: suitable for any type?", "malloc returns max_align_t-aligned storage, suitable for any fundamental alignment; over-aligned needs aligned_alloc/posix_memalign or C++ aligned new", "Suitable for alignas(4096) too", "Only char-aligned", "Alignment varies per allocation (4 bytes)", "malloc guarantees alignment for fundamental types (typically 16). Over-aligned needs dedicated APIs.", "alignas(large) exceeds malloc guarantee.", "Fundamental types fine.", "Guarantee is max_align_t, not per-alloc random.", "medium"),
Q("delete nullptr vs delete on uninitialized pointer?", "delete nullptr is a no-op; delete uninitialized pointer is UB (garbage address freed)", "Both UB equally", "Both no-ops", "Uninitialized delete clamps to null", "Null is special-cased; garbage is not. Always initialize pointers (nullptr default) - uninitialized delete is a classic crash.", "Null delete is defined safe.", "Garbage free corrupts/crashes.", "No clamping exists.", "easy"),
Q("new T[0] / new T[n] with n=0: result?", "Valid unique pointer to zero-size allocation; delete[] still required; dereferencing is UB", "Compile error", "Returns nullptr (null is the empty array)", "Throws bad_array_new_length", "Zero-size array new is legal and distinct from null. Tests must not assume null.", "Legal allocation.", "Dereference UB; delete[] fine.", "No throw for n==0.", "medium"),
Q("Exception safety: new Widget[] where element 3's ctor throws?", "Constructed elements 0..2 are destroyed, storage freed, exception propagates (no leak)", "Leaks elements 0..2", "Ctor retry loop", "Aborts process", "Array new cleans up partially constructed elements before rethrowing - strong cleanup built into the language.", "Language guarantees cleanup.", "No retry semantics.", "Exception propagates normally.", "hard"),
    ]

def _fam_alloc(fam, Q):
    pool = ["Heap allocation (new/malloc)", "Stack allocation (automatic)", "Static storage", "Placement (in existing storage)"]
    expl = {
        "Heap allocation (new/malloc)": "Obtained from the allocator; lifetime is manual (free/delete) or RAII-managed.",
        "Stack allocation (automatic)": "Block-scope storage on the call stack; dies at scope exit, subject to overflow.",
        "Static storage": "Program-lifetime storage (global/static); zero-initialized, never freed.",
        "Placement (in existing storage)": "Construction inside caller-provided raw storage; allocation and lifetime are the caller's problem.",
    }
    why = {
        "Heap allocation (new/malloc)": "Allocator-obtained storage is heap/dynamic, not stack/static/placement.",
        "Stack allocation (automatic)": "Automatics live on the stack frame, managed by scope.",
        "Static storage": "Globals/statics persist for the program, unmanaged by allocation calls.",
        "Placement (in existing storage)": "Placement new constructs without allocating; storage pre-exists.",
    }
    cases = [
        "std::make_unique<Widget>()",
        "int local_array[16]; inside a function",
        "static int call_count; inside a function",
        "new (buf) Widget{} where buf is a byte array",
        "std::vector<int> heap-backed elements (vector's buffer)",
        "function parameter int level",
        "namespace-scope double g_gain;",
        "placement construction into a std::aligned_storage/member buffer",
        "range-for loop variable",
        "new int[128] array buffer",
        "thread_local int scratch (per-thread static - closest: static storage)",
        "char* p = (char*)malloc(1024);",
    ]
    cases[10] = ("thread_local int scratch (per-thread static storage)", "Static storage")
    out = []
    fam(out, Q, "Allocation kind: {c} uses:", pool, expl, why, cases, "easy")
    return out

def _fam_bug(fam, Q):
    pool = ["Leak", "Double-free", "Use-after-free / dangling", "Buffer overflow"]
    expl = {
        "Leak": "Allocation becomes unreachable while still allocated (lost pointer) - memory never returned.",
        "Double-free": "Same storage freed twice; allocator metadata corrupted - UB/crash.",
        "Use-after-free / dangling": "Access after lifetime end (delete/scope exit/reallocation) - UB, ASan-detectable.",
        "Buffer overflow": "Write/read past the allocation's bounds into adjacent storage - UB/corruption.",
    }
    why = {
        "Leak": "Leaks are about lost reachability, not invalid access or double release.",
        "Double-free": "Double-free is a repeated release, distinct from lost handles or bad accesses.",
        "Use-after-free / dangling": "UAF is access after free; leaks keep storage (valid but lost).",
        "Buffer overflow": "Overflow crosses bounds; it need not involve freeing at all.",
    }
    cases = [
        ("p = new int; p = new int; (first lost)", "Leak"),
        ("delete p; delete p;", "Double-free"),
        ("int* p = new int; delete p; *p reads", "Use-after-free / dangling"),
        ("char buf[8]; strcpy(buf, \"0123456789ABCDEF\");", "Buffer overflow"),
        ("return address of local (int* f() { int x; return &x; })", "Use-after-free / dangling"),
        ("free(p); free(p);", "Double-free"),
        ("p reassigned inside helper without freeing old (owner reseat)", "Leak"),
        ("int a[3]; a[3] = 99;", "Buffer overflow"),
        ("vector push_back invalidating saved .data() pointer then deref", "Use-after-free / dangling"),
        ("pool slot released twice to free-list", "Double-free"),
        ("close() without freeing a malloc'd buffer on error path", "Leak"),
        ("strcpy into heap buffer sized for 16 with 64-char source", "Buffer overflow"),
    ]
    out = []
    fam(out, Q, "Bug class: {c} is a:", pool, expl, why, cases, "medium")
    return out

def _hw5(fam, Q):
    return [
Q("int* p = (int*)malloc(sizeof(int) * count); count from untrusted input 0: result?", "malloc(0) may return null or a unique pointer; dereferencing either as int[count] elements is UB - validate counts", "Returns 1 element guaranteed", "Throws on zero", "Crash guaranteed", "malloc(0) semantics are implementation-defined (null or minimal chunk). Treating it as a 0/1-element buffer is a classic hazard.", "No element guaranteed.", "malloc never throws.", "May succeed; use is still unsafe.", "medium"),
Q("Alignment requirement violated: reinterpret_cast<Widget*>(char_buf) without alignas storage?", "UB if buf's address is not aligned for Widget (misaligned access); ensure storage alignment via alignas/std::aligned_storage", "Fine: casts fix alignment", "Compiler inserts padding automatically", "Works on x86 always (defined)", "Alignment is a precondition of lifetime/ access: misaligned typed access is UB even where hardware tolerates it.", "Casts do not align storage.", "Padding applies to members, not raw buffers.", "x86 tolerance does not make it defined.", "hard"),
Q("Slot map / generational handle advantage over raw pointers for pools?", "Handle carries generation counter: stale handles detect reuse (ABA) instead of silently aliasing a new occupant", "Faster than pointers always", "No index arithmetic needed", "Eliminates bounds checks", "Generational indices turn use-after-free into a detectable mismatch - the core safety win of slot maps beyond allocation speed.", "Safety, not just speed.", "Indices are arithmetic but checked.", "Checks are the point.", "hard"),
Q("Free-list node reuse: freeing writes next-pointer into freed slot - hazard?", "Freed memory is overwritten (poisoning): reading old data after free is meaningless/UB; debuggers show list links", "Data preserved intact for forensics", "Free slots retain values", "Safe to read freed pool memory", "Free-list threading scribbles freed storage; use-after-free reads logic values - never rely on freed contents.", "Free-list reuses bytes as links.", "Contents are overwritten.", "Access after free is UB.", "medium"),
Q("new-expression evaluation order: allocation vs constructor args?", "Storage is obtained first, then initializer evaluated; ctor throw still frees storage", "Args evaluated first; failure leaks storage", "Ctor runs before allocation (placement semantics)", "Argument evaluation order unspecified and leak-prone", "new T(args): allocate, then construct; if construction throws, storage is released automatically (no leak).", "Allocation precedes construction.", "Placement is a different spelling.", "No leak: language cleans up.", "medium"),
Q("Widget* w = new Widget; w = nullptr; (leak?) in long-running server?", "Leaks one Widget per occurrence: RSS grows unboundedly until restart/OOM", "OS reclaims at scope exit", "Garbage collector frees", "Valgrind-invisible (still leaks legally?)", "Raw new has no GC or scope reclamation; losing the address leaks permanently. Unique_ptr/RAII is the structural fix.", "No scope reclamation for heap.", "No GC in C++.", "Visible to leak checkers at exit.", "easy"),
    ]

def _hw6(fam, Q):
    return [
Q("Transparent huge pages / mmap for large buffers: benefit class?", "Fewer TLB misses/page faults for large contiguous regions vs many small mallocs (performance, not correctness)", "Eliminates bounds checking", "Zero-initializes automatically (mmap does zero-fill anonymous pages - defined)", "Removes need for delete", "mmap-backed storage reduces TLB pressure and gives page-granular control; anonymous mappings are zero-filled (defined), but lifetime management remains manual.", "Bounds are still your code's problem.", "Zero-fill is true for anonymous mmap.", "Freeing still explicit (munmap).", "medium"),
Q("Why does heap allocation on a hot path violate zero-allocation designs?", "malloc/new can block, contend on locks, fragment, and vary in latency (syscalls) - breaking per-slot deadlines", "Heap memory is always faster", "Allocation is free if cached", "Only correctness matters on hot paths", "Allocators take locks/syscalls and have variable latency; RT designs preallocate pools/arenas and never allocate after warm-up.", "Latency variance is the enemy, not average speed.", "Cached or not, lock/syscall risk remains.", "Deadlines + jitter are the point.", "medium"),
Q("int* p = new int(5); int* q = p; delete p; delete q;?", "Double-free UB: two aliases, one allocation", "Each alias frees its own copy", "Second delete is no-op due to alias tracking", "Compile error (multiple owners)", "Raw pointers have no ownership tracking; aliases double-free. Unique ownership (unique_ptr) makes this unrepresentable.", "Aliases share one allocation.", "No alias tracking exists.", "Compiles; UB at runtime.", "medium"),
Q("Stack vs heap lifetime for 'return std::string(...)' by value?", "Heap buffer (if large) owned by the returned string object; move elision transfers it safely - no dangling", "Stack buffer dangles on return", "Static storage used", "Copy on return makes it safe only", "Returning owning containers by value is safe: ownership moves (heap buffer + SSO handled internally). Dangling applies to views/pointers/references into locals, not owning values.", "Owning values transfer safely.", "No static involvement.", "Move/elision is the mechanism, not copy necessity.", "easy"),
Q("Guard page / ASan redzone purpose for heap overflows?", "Poisoned redzones around allocations detect overflow/UAF under sanitizers (debug/CI), at performance cost", "Prevents overflow in production", "Zero-cost always", "Replaces bounds-checked containers", "Sanitizer redzones catch errors in tests; production relies on discipline/containers, not poisoning.", "Detection, not prevention.", "Significant slowdown/memory overhead.", "Containers help but are not the redzone.", "medium"),
Q("std::aligned_storage<T>::type storage; Widget* w = new (&storage) Widget; alignment guaranteed?", "Storage is suitably aligned for T (that's aligned_storage's contract); w valid until explicit dtor", "Byte storage, alignment luck", "Heap-allocated by aligned_storage", "Compile error: aligned_storage deprecated trap", "aligned_storage (C++11, deprecated in C++23 in favor of alignas buffers) guarantees alignment. (Modern: alignas(T) std::byte buf[sizeof(T)]).", "Alignment is aligned_storage's guarantee.", "No allocation occurs.", "Deprecated-not-removed; still functional.", "medium"),
    ]

def _fam_pair(fam, Q):
    pool = ["Matched pair (correct)", "Mismatch: UB", "delete nullptr (no-op, correct)", "Leak (never freed)"]
    expl = {
        "Matched pair (correct)": "Allocation and release forms correspond; lifetime is properly ended - the only fully correct pattern.",
        "Mismatch: UB": "Mixed forms (new/delete[], malloc/delete, placement/delete) are undefined behavior.",
        "delete nullptr (no-op, correct)": "Deleting/resetting a null pointer is defined and safe - idiomatic after manual nulling.",
        "Leak (never freed)": "Storage is never released; reachable or not, it is not returned to the allocator.",
    }
    why = {
        "Matched pair (correct)": "Matched pairs are the definition of correct manual lifetime management.",
        "Mismatch: UB": "UB cannot be relied on, however often it 'works'.",
        "delete nullptr (no-op, correct)": "Null release is specified as a no-op, unlike mismatched forms.",
        "Leak (never freed)": "Leaks are about non-release, not about form mismatches.",
    }
    cases = [
        ("p = new int; delete p;", "Matched pair (correct)"),
        ("p = new int[10]; delete p;", "Mismatch: UB"),
        ("p = nullptr; delete p;", "delete nullptr (no-op, correct)"),
        ("p = new int; (no delete anywhere)", "Leak (never freed)"),
        ("p = (int*)malloc(40); free(p);", "Matched pair (correct)"),
        ("p = (int*)malloc(40); delete p;", "Mismatch: UB"),
        ("auto up = make_unique<int>(); (RAII scope exit)", "Matched pair (correct)"),
        ("placement objects never destructed (raw buf, no dtor call)", "Leak (never freed)"),
        ("p = new int[10]; delete[] p;", "Matched pair (correct)"),
        ("void* buf = malloc(64); delete (char*)buf;", "Mismatch: UB"),
        ("unique_ptr reset on already-null pointer", "delete nullptr (no-op, correct)"),
        ("arena allocations, arena never reset/released", "Leak (never freed)"),
    ]
    out = []
    fam(out, Q, "Pairing: {c} is:", pool, expl, why, cases, "medium")
    return out

def _hw7(fam, Q):
    return [
Q("Why prefer std::vector<T> over new T[n] for owning arrays?", "RAII lifetime, bounds-aware size, moves, and exception safety come free; raw new[] is manual and leak-prone", "Vector never allocates heap", "Vector elements are stack-allocated", "new[] is faster always", "Containers manage storage + lifetime via RAII; new[] requires matching delete[] and manual exception cleanup.", "Vectors heap-allocate their buffers (SSO aside).", "Buffers are heap/dynamic.", "Speed is workload-dependent; safety is structural.", "easy"),
Q("std::unique_ptr<T[]> vs T* + delete[] for arrays?", "unique_ptr<T[]> owns and delete[]s automatically, exception-safe; raw pair is manual", "Identical", "unique_ptr<T[]> cannot hold arrays", "Raw pointers are bounds-checked", "unique_ptr<T[]> is the RAII array owner (subscript, .get(), automatic delete[]). T[] in unique_ptr<T> is the classic mismatch trap.", "Forms differ: T[] vs T.", "unique_ptr<T[]> accepts new T[N] by design.", "No bounds checking either way.", "medium"),
Q("Out-of-memory in a noexcept function using throwing new?", "Allocation failure throws bad_alloc; escaping noexcept -> std::terminate (abort)", "Returns nullptr gracefully", "Retrys smaller", "Process continues with null", "noexcept + throw = terminate. Hot/noexcept code must use nothrow allocation + explicit failure handling.", "Throwing through noexcept terminates.", "No silent null.", "No shrink retry.", "hard"),
Q("Why do hot paths pre-size pools at startup (NFR-style bounded memory)?", "Allocation latency/locking/syscalls vanish from the timed path; RSS is predictable (formula from config)", "Pools are always faster than malloc", "Pre-sizing prevents all fragmentation", "Startup cost is free", "Preallocation trades startup time/memory for deterministic per-slot behavior - the core RT design move.", "Predictability, not raw speed, is the goal.", "Fragmentation is bounded by fixed slots instead.", "Startup cost is the explicit trade.", "medium"),
Q("Reading beyond a heap allocation into the next chunk's metadata bytes?", "UB and information corruption risk - heap over-read; ASan redzones catch in tests", "Defined padding read", "Safe slack bytes", "Implementation-defined padding is readable", "Bytes past the requested size are not part of the object; reads are UB and may hit poisoned redzones.", "No defined slack ownership.", "Slack is allocator metadata, not yours.", "UB, not defined padding.", "hard"),
Q("std::malloc(0) / new char[0] distinctions beginners miss?", "malloc(0): null or unique; new char[0]: valid distinct pointer - neither is dereferenceable", "Both return nullptr always", "Both throw", "Both hold 1 byte", "Zero-size semantics differ by allocator and never license dereference. Guard with size checks.", "malloc(0) is implementation-defined.", "new char[0] does not throw.", "Zero elements in both.", "medium"),
    ]

def _fam_stmt(fam, Q):
    pool = ["True", "False", "True only if consistently applied in every TU", "Implementation-defined"]
    expl = {"True": "Holds unconditionally.", "False": "Wrong - opposite/no rule applies.", "True only if consistently applied in every TU": "ODR-visible consistency is the programmer's burden.", "Implementation-defined": "Vendor-documented latitude."}
    why = {"True": "Unconditional truth, no caveat.", "False": "False regardless of vendor/TU.", "True only if consistently applied in every TU": "Only ODR definitions need cross-TU consistency.", "Implementation-defined": "Vendor latitude, not semantic freedom."}
    cases = [
        ("'delete nullptr is a no-op'", "True"),
        ("'delete on malloc memory is fine'", "False"),
        ("'class layout from a macro must match in all TUs'", "True only if consistently applied in every TU"),
        ("'malloc(0) return value (null vs unique)'", "Implementation-defined"),
        ("'Array new must pair with delete[]'", "True"),
        ("'Stack overflow is a defined exception'", "False"),
        ("'Over-aligned new works in C++17+'", "True"),
        ("'void* alignment covers alignas(4096)'", "False"),
    ]
    out = []
    fam(out, Q, "Judge: {c}.", pool, expl, why, cases, "medium")
    return out

def _hw8(fam, Q):
    return [
Q("int* p = new int{10}; int* q = p; delete p; *q?", "UB: alias use-after-free (both names dangle)", "Reads 10 (alias keeps alive)", "Compile error (double owner)", "Reads 10 guaranteed (no reuse yet)", "Aliases do not extend lifetime; q dangles exactly like p. Unique ownership prevents this representation.", "No lifetime tracking for raw pointers.", "Compiles; UB at runtime.", "Reuse timing irrelevant - still UB.", "medium"),
Q("Why 'delete p; p = nullptr;' manual idiom?", "delete nullptr is a safe no-op, so repeat deletes stay defined instead of double-free UB", "delete nulls p automatically anyway", "nullptr assignment frees again", "Performance optimization", "Manual nulling converts double-delete UB into defined no-ops. (unique_ptr makes it structural.)", "delete never nulls the variable.", "Assigning nullptr frees nothing.", "Safety idiom, not speed.", "easy"),
Q("vector<int> v(1000000) local: where do elements live?", "Heap buffer (dynamic); the vector object itself is automatic (stack)", "All stack (would overflow)", "Static storage", "Placement storage", "Containers split: control object automatic, buffer dynamic. Large element counts do not overflow the stack by themselves.", "Element buffer is heap.", "Not static.", "Not placement.", "easy"),
Q("new T[n] (non-trivial ctor) then delete[] destruction order?", "Elements destructed in reverse construction order (n-1..0), then storage freed", "Forward order 0..n-1", "Only first element destructed", "No destruction (resource leak)", "Array destruction mirrors construction in reverse - symmetric RAII at element level.", "Reverse order is specified.", "All elements are destroyed.", "Per-element release occurs.", "medium"),
Q("Free-list corruption via double-release to a raw pool?", "Same slot enters free-list twice -> double-issuance/corruption; checked pools add generations/poison", "Allocator detects always", "OS page-protects slots", "Raw pointers carry generations", "Raw pools trust callers; double-release is UB/bug. Generational handles detect stale reuse instead of silent aliasing.", "No universal detection.", "Slots are not page-protected.", "Generations belong to handles/slot maps.", "hard"),
Q("new Incomplete[n] with incomplete type?", "Ill-formed: size/destruction needs a complete type at the point of new/delete[]", "Allocates opaque bytes fine", "Size guessed as pointer size", "Runtime size query", "Completeness is required where ctors/dtors run and storage is sized.", "Size must be known at compile time.", "No guessing.", "Completeness is compile-time.", "hard"),
Q("'char* p = new char[size]; p[size] = 0;' sentinel write?", "UB: index size is one-past-the-end - overflow", "Defined null-termination idiom", "Writes into reserved byte", "Safe: new adds a sentinel byte", "Arrays have exactly size elements; [size] is outside. Use size+1 allocation for a terminator.", "No sentinel byte exists.", "No reserved tail byte.", "Overflow is UB (ASan catches).", "medium"),
    ]

def _hw9(fam, Q):
    return [
Q("Arena + placement new lifecycle?", "Bump-allocate, placement-construct; dtors explicit if resources held; reset arena wholesale to reclaim", "Per-object delete returns slots", "Arena frees per dtor", "Objects auto-move on growth", "Arenas skip per-object freeing; reset reclaims everything at once (dtors must run first if they hold resources).", "No per-object return.", "Wholesale reset only.", "Arenas do not move objects.", "hard"),
Q("Leak report 'still reachable' at exit vs growing RSS?", "Still-reachable static owners are benign by design; growing RSS is the production leak signal", "All exit leaks equally bugs", "Flat RSS proves no leak", "Sanitizers always false-positive", "Distinguish definitely-lost from still-reachable at exit; production growth is the actionable signal.", "Reachability class matters.", "Flat RSS is evidence, not proof.", "Reports are accurate; read them precisely.", "medium"),
Q("'new int[f()]' where f() throws?", "No leak: allocation precedes/follows per sequencing and partial failure cleans up; exception propagates", "Leaks storage", "Allocates garbage size", "Aborts", "If size evaluation throws, nothing was allocated. Partial-construction failure frees storage automatically.", "No storage obtained yet.", "Size never computed.", "Exception propagates normally.", "hard"),
Q("alignas(32) float buf[8] purpose?", "Address alignment for SIMD loads/stores (faults/slowdowns otherwise)", "Cosmetic", "Guarantees heap placement", "Increases cache size always", "alignas controls address modulo; SIMD alignment is correctness+performance precondition.", "Functional, not cosmetics.", "Storage kind unchanged.", "May waste padding instead.", "medium"),
Q("unique_ptr<T, PoolDeleter> for pool objects?", "Custom deleter returns slot to pool: RAII ownership without new/delete pairing", "Deleter ignored for pools", "Requires shared_ptr", "Deleter must call delete", "Custom deleters adapt unique_ptr to any release protocol (pool release, fclose, munmap).", "Deleters define release.", "unique_ptr suffices.", "Deleter defines the release call.", "medium"),
Q("Releasing a foreign (non-pool) pointer to a pool?", "UB/corruption: free-list metadata assumes pool-owned slots; validate ownership in debug", "No-op safely", "Allocator sorts it out", "Compile error always", "Foreign frees loop/corrupt the free list, causing double-issuance. Ownership checks are debug discipline.", "No automatic validation.", "Metadata corruption follows.", "Compiles; UB at runtime.", "hard"),
Q("alloca(0) / zero-size VLA reliance?", "Unspecified: never rely on usable storage from zero-size stack allocation", "Returns 1 byte", "Throws bad_alloc", "Guaranteed nullptr", "alloca(0) behavior is implementation territory; zero sizes are bugs to validate, not features.", "No usable byte guaranteed.", "No throw semantics.", "Null not guaranteed.", "medium"),
    ]

# >>NEXT<<
QUESTIONS = build("t04", [_hw1, _hw2, _hw3, _hw4, _fam_alloc, _fam_bug, _hw5, _hw6, _fam_pair, _hw7, _fam_stmt, _hw8, _hw9])