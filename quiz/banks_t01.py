# t01: How a Program Comes to Life - compilation, linking, ODR, initialization
from qhelp import make, family, build, part

def _hw1(fam, Q):
    return [
Q("What is a translation unit (TU)?", "One source file expanded by preprocessing (headers inlined textually) and compiled independently before linking", "A .cpp file that includes no headers", "One function plus every function it calls", "The final executable after linking all object files", "A TU is one source file plus everything its #includes splice in, compiled on its own. The compiler never sees other .cpp files, so cross-file calls resolve at link time.", "A TU almost always includes headers; preprocessing splices them in.", "Functions are not the unit of compilation; a TU may hold many functions.", "That is the linked program image - the linker's output, not a TU.", "easy"),
Q("Build fails: 'undefined reference to foo()'. Which stage reports this, and what does it mean?", "Linker: a call to foo() was compiled, but no definition of foo() was linked into the program", "Compiler: foo() is not declared in this file", "Preprocessor: the header declaring foo() was not found", "Assembler: the call instruction encoding is invalid", "The compiler emits a call stub expecting a definition later; merging object files found none - typically a missing .cpp in the build or a signature mismatch changing the mangled name.", "An undeclared name fails at compile time, before object code exists.", "A missing header fails in preprocessing, much earlier.", "The assembler does not resolve cross-file symbols; the linker does.", "easy"),
Q("A header defines one ordinary (non-inline, non-template) function; two .cpp files include it.", "Link error: multiple definition - each TU emits its own strong copy of the function", "The compiler silently keeps only the first copy", "It works: the linker deduplicates identical functions automatically", "Crash the first time the second copy is called", "Each TU emits a strong global symbol with the same mangled name. The linker refuses to merge strong duplicates - the ODR allows exactly one definition per function program-wide.", "Compilers do not silently discard strong definitions; merging applies only to inline/template (COMDAT) symbols.", "Deduplication applies to inline and template code, not ordinary functions.", "The failure occurs at link time, before the program runs.", "medium"),
Q("Global g1's constructor (a.cpp) reads global g2 (b.cpp); sometimes g2 is still zero. Why?", "Static initialization order fiasco: cross-TU dynamic initialization order is unspecified, so g2 may not exist yet", "A data race between the two constructors", "The linker discarded g2 because main() never references it", "g2 was destroyed before g1 was constructed", "Within one TU order is definition order; across TUs it is unspecified. Reading g2 before its initialization uses an object whose lifetime has not begun. Fix: construct-on-first-use (function-local static).", "Pre-main initialization is single-threaded; there is no race.", "Unreferenced status does not drop globals with dynamic initializers.", "Destruction runs after main, in reverse order of completed construction.", "hard"),
Q("Why does an inline variable (C++17) in a header exist? What does it guarantee?", "One shared instance program-wide although the definition appears in many TUs (merged by the linker)", "Storage is eliminated and every access is inlined", "The variable becomes usable in constant expressions everywhere", "Each TU gets its own copy, like internal linkage", "Inline variables may be defined in many TUs (ODR-exempt) yet denote one entity: the linker merges the weak copies into a single instance. It is the modern header-global idiom.", "Inline here governs linkage identity, not access optimization; one object remains.", "That is constexpr's promise; inline alone does not imply it.", "A per-TU copy is internal linkage (static) - the opposite guarantee.", "medium"),
Q("Omitting extern \"C\" breaks a C/C++ boundary. Why?", "C++ mangling encodes signature into the symbol name; extern \"C\" suppresses it so the symbol is the plain name C expects", "Mangling encrypts symbols against reverse engineering", "extern \"C\" makes the function thread-safe without synchronization", "Mangling resolves overloads at link time via register matching", "C++ needs distinct symbols per overload, so the compiler encodes the signature (e.g. _Z3fooi). C expects plain 'foo'; extern \"C\" disables mangling on both sides.", "Mangling is a reversible, vendor-specific encoding - not encryption.", "Language linkage is unrelated to thread-safety.", "Overload choice happens at compile time; mangling only names the winner.", "medium"),
    ]

def _hw2(fam, Q):
    return [
Q("A .cpp includes a header that does not exist. What fails FIRST?", "Preprocessing: fatal error, header not found - compilation never starts", "Linking: undefined reference to the header's symbols", "The compiler proper: syntax error inside the missing header", "Nothing: the include is silently skipped", "Stages run in order: preprocessing splices #include files first. A missing file stops everything; compiler proper and linker never run.", "Linking happens last, after every TU compiles.", "There is no header to parse, so no syntax error inside it exists.", "Missing includes are fatal (unless guarded by __has_include).", "easy"),
Q("Header H defines class Widget. Two TUs compiled it with different macros changing a member's type. No compile/link error. Real problem?", "ODR violation (ill-formed, NDR): two definitions of Widget, so member offsets differ per TU - silent UB when objects cross TU boundaries", "Nothing: the linker selects the wider definition", "A harmless macro-redefinition warning", "Safe: each TU uses only its own layout consistently", "The ODR demands one definition per entity program-wide. Two class definitions are ill-formed NDR; in practice members land at different offsets depending on which TU touches the object.", "Linkers match symbol names, not layouts; they cannot reconcile this.", "The consequence is UB, not a benign warning.", "Objects routinely cross TU boundaries (returned by one TU, used in another).", "hard"),
Q("Two function-local statics guarded by C++11 magic statics: 'static Cache c = build();' first accessed concurrently by two threads.", "build() runs exactly once; the second thread blocks until initialization finishes", "Both threads may run build() concurrently; one result wins", "It was initialized before main on the main thread", "It data-races unless you add your own mutex", "Since C++11, function-local static initialization is thread-safe: a compiler guard serializes first access. This underpins construct-on-first-use singletons.", "Double initialization is exactly what the guard prevents.", "Function-local statics initialize lazily on first use, not at startup.", "Unsynchronized first access was pre-C++11 behavior, not current.", "medium"),
Q("Template definition lives in a .cpp; header only declares it; another TU calls it. Result?", "Link error: undefined reference - the caller TU cannot see the definition, so it cannot instantiate", "Works: the linker finds the definition in the .cpp", "Works, but only at -O0", "Compile error inside the defining TU", "Instantiation is per-TU from visible definitions. The defining TU compiled only the pattern; no concrete symbol exists for the caller to link against. Hence definitions live in headers or are explicitly instantiated.", "The linker resolves symbols, not templates; no body exists to find.", "Optimization level does not affect instantiation visibility.", "The defining TU is fine; failure surfaces at link in the caller.", "easy"),
Q("Calling an un-mangled C library function from C++ without extern \"C\" gives 'undefined reference to _Z1fv...'. Cause?", "Linkage mismatch: mangling produced a different symbol name than the library exports", "The library was compiled without optimization", "sqrt-style functions are macros and never reach the linker", "The CPU lacks a hardware instruction for the operation", "Symbol names must match exactly across the boundary. A missing extern \"C\" mangles the caller's reference while the library exports the plain name.", "Optimization level never changes symbol names.", "A macro would expand away; here a real symbol reference exists but mismatches.", "x86-64 SSE always provides the instruction; this is a naming issue.", "easy"),
Q("What distinguishes constant initialization from dynamic initialization of a namespace-scope object?", "Constant: done at compile/load time from a constant expression, no user code; dynamic: constructors run before main in unspecified cross-TU order", "Constant happens inside main's first line; dynamic at exit", "Two names for the same mechanism", "Dynamic is performed by the linker; constant by the loader", "Constantly-initialized objects are ready before any dynamic initialization and are safe to touch during other globals' construction. Dynamic initialization calls constructors - where init-order bugs live.", "Both run before main; exit-time work is destruction.", "They differ in timing and cross-TU safety guarantees.", "Initialization order is a language/runtime matter, not linker merging.", "hard"),
    ]

def _hw3(fam, Q):
    return [
Q("Same code: -O0 sensible, -O2 garbage. Most likely cause?", "Undefined behavior in the source (uninitialized read, signed overflow, dangling reference) exploited by the optimizer at -O2", "The -O2 optimizer corrupts random variables", "UB exists only at -O2 by definition", "The program is correct; -O0 miscompiles", "UB means no requirements are imposed; optimizers assume it never happens and transform accordingly. Garbage-at-O2/clean-at-O0 is the classic UB signature, not an optimizer bug.", "Battle-tested optimizers rarely err; source UB is the usual cause.", "UB is a property of the program; flags only change its visibility.", "Conforming programs must behave identically at both levels.", "medium"),
Q("Main downside of a unity (jumbo) build merging many .cpp files into few TUs?", "Cross-file macro/name collisions (shared using-directives, anonymous namespaces) and whole-TU rebuilds on any single-file edit", "Optimization is disabled in unity builds", "Executables are always smaller", "The linker is bypassed", "Unity builds concatenate sources: macros and using-directives leak between files, causing order-dependent collisions, and incremental rebuild granularity is lost.", "Optimization is unaffected; the costs are coupling and rebuild size.", "Size is incidental, not the defining trade-off.", "The linker still runs; fewer TUs is the benefit.", "medium"),
Q("A precompiled header (PCH) is stale after a popular header changes. Typical symptom?", "Bizarre errors or silent miscompiles until PCH rebuild: TUs compile against yesterday's serialized declarations", "Only multiple-definition link errors", "No downside; PCHs perfectly self-invalidate always", "The compiler refuses PCHs after the first edit", "A PCH snapshots compiler state; missed invalidation means TUs trust stale declarations. Proper build systems hash PCH inputs; hand-rolled setups are the footgun.", "Multiple definitions are linkage, not PCH freshness.", "Stale-PCH bugs are well known; tracking mitigates, not eliminates by magic.", "Compilers accept PCHs; freshness is the build system's responsibility.", "easy"),
Q("'void f(int);' declared identically in TU1 and TU2, defined once in TU3. Same entity?", "Yes: identical declarations in the same scope denote one function program-wide", "No: each TU owns a private f", "Only if both TUs include the same header path", "No: shared functions must be declared in headers", "Entity identity is by scope+signature, not file. Headers are a consistency convention; hand-copied declarations risk drift (link-time mangled-name mismatch).", "Per-TU copies apply only to internal-linkage entities.", "File paths are irrelevant to identity.", "Headers help humans; the language rule is signature-based.", "easy"),
    ]

def _hw4(fam, Q):
    return [
Q("What does --no-undefined protect when linking a shared library?", "Link fails immediately if the .so references undefined symbols, instead of deferring errors to consumers at load", "Faster linking by skipping symbol resolution", "Undefined symbols resolve from any loaded library at runtime", "Every symbol becomes weak automatically", "Shared libraries may link with undefined symbols by default (resolved from the main program at load). --no-undefined turns missing dependencies into link-time errors where introduced.", "It adds strictness; nothing is skipped.", "That permissive resolution is the default being disabled.", "Weak conversion is unrelated to requiring definitions.", "medium"),
Q("Compiled with -fvisibility=hidden; client link fails on a public API function lacking attributes. Why?", "The symbol is absent from the .so's dynamic exports, so clients cannot bind to it", "Visibility strips only debug symbols; exports remain", "Clients should receive an inlined copy automatically", "Library global constructors stop running", "Hidden visibility keeps symbols out of dynamic exports unless annotated visibility(\"default\"). Public APIs need an export macro; unannotated ones vanish.", "It governs the dynamic symbol table, not debug info.", "No automatic cross-library inlining occurs.", "Initializers still run via .init_array regardless of visibility.", "medium"),
Q("New .cpp forgotten in CMakeLists: compiles fine, link fails. Why no compiler warning?", "Separate compilation: each TU is compiled against declarations only, blind to other files; only the linker sees the whole program", "The compiler suppresses warnings about missing files", "CMake tells the compiler to ignore symbols from unlisted files", "Undefined references are runtime errors", "Each TU compiles in isolation. Missing definitions are detectable only when object files merge - the link error is the model working as designed.", "Nothing is suppressed; the compiler lacks the information entirely.", "CMake lists files; it does not hide link errors.", "Undefined reference is a static link-time error, caught before the program exists.", "easy"),
Q("Linker meets 5 identical COMDAT copies of an inline function. What happens?", "One copy kept, duplicates discarded; all references bind to the single surviving instance", "Multiple-definition error without --allow-multiple-definition", "Copies are concatenated into one longer function", "Winner randomized per run, changing semantics", "Inline/template/inline-variable symbols are weak COMDAT; the linker merges duplicates by design - that makes header definitions legal across TUs.", "That error is for strong symbols; weak duplicates merge silently.", "Identical copies are deduplicated, not concatenated.", "Choice is arbitrary but semantically irrelevant under the ODR.", "medium"),
Q("Destruction order of namespace-scope objects across TUs is:", "Exact reverse of the order their constructors completed initialization", "Definition order in the alphabetically first TU", "Unspecified, unrelated to construction; each TU destroys independently", "Always identical to construction order", "Construction order across TUs is unspecified, but destruction deterministically unwinds it in reverse completion order - code may rely on that, never on cross-TU construction order.", "No alphabetical/filename rule exists in the language.", "Teardown is strictly ordered; arbitrary order would make safe teardown impossible.", "Construction is unspecified across TUs; destruction is its exact reverse.", "hard"),
Q("'int a = f(); int b = g();' where f() reads b. Within one TU. Result?", "a initializes before b (definition order); f() reads b before its lifetime begins - UB, masked in practice by zero-initialization", "Defined: TUs initialize in reverse definition order, so b is ready", "A link-time error only", "Defined: reading the zero-initialized value is harmless", "Within a TU, order is definition order: a then b. Reading b during a's initialization is UB; value-initialization merely masks it until you reorder or change types.", "Reverse order applies to destruction, not initialization.", "It compiles and links; the failure is runtime UB.", "Zero storage guarantees bytes exist, not that lifetime has begun.", "hard"),
    ]

def _fam_stages(fam, Q):
    pool = ["Preprocessor", "Compiler proper", "Assembler", "Linker"]
    expl = {
        "Preprocessor": "Textual stage: #include splicing, macro expansion, conditional inclusion - before any parsing.",
        "Compiler proper": "Parses, checks types, generates code per TU - it never sees other .cpp files.",
        "Assembler": "Turns assembly text into machine code and relocatable object files; it does not resolve cross-file symbols.",
        "Linker": "Merges all object files, resolves symbol definitions/references, lays out the final image.",
    }
    why = {
        "Preprocessor": "Preprocessing is purely textual and runs before parsing; it cannot check types or links.",
        "Compiler proper": "The compiler proper works per TU; cross-TU symbol resolution is not its job.",
        "Assembler": "The assembler encodes instructions; definition-vs-reference resolution belongs to the linker.",
        "Linker": "Linking is the final stage; it never sees source text or expands macros.",
    }
    cases = [
        ("'magic' is not replaced: #define NAME get_name() then writing NAME2 left unexpanded because expansion only applies to whole tokens", "Preprocessor"),
        ("'no matching function for call': argument types do not match any visible declaration", "Compiler proper"),
        ("'Error: junk at end of line' from the .s file: invalid assembly text produced for an exotic instruction", "Assembler"),
        ("warning: relocation against a discarded section / 'undefined reference' while merging objects", "Linker"),
        ("'#include <missing.hpp>' -> fatal error: No such file or directory", "Preprocessor"),
        ("'cannot convert int to Widget*': type checking during code generation", "Compiler proper"),
        ("'undefined reference to Widget::draw() const': every TU compiled, but no definition exists", "Linker"),
        ("macro arity error: 'macro \"MAX\" passed 3 arguments, but takes just 2'", "Preprocessor"),
    ]
    out = []
    fam(out, Q, "A build error reads: {c}. Which stage produces it?", pool, expl, why, cases, "easy")
    return out

def _fam_linkage(fam, Q):
    pool = ["External linkage", "Internal linkage", "Inline (external, ODR-exempt)", "No linkage"]
    expl = {
        "External linkage": "Visible program-wide by mangled name; exactly one definition may exist.",
        "Internal linkage": "Visible only in its TU; each TU including it gets a distinct entity.",
        "Inline (external, ODR-exempt)": "External identity but definitions may repeat in every TU; the linker merges them into one instance.",
        "No linkage": "Visible only within its scope; storage is typically automatic and the name perishes at scope exit.",
    }
    why = {
        "External linkage": "External entities are shared program-wide and cannot be duplicated.",
        "Internal linkage": "Internal entities are TU-private - no cross-TU sharing occurs.",
        "Inline (external, ODR-exempt)": "Inline only deduplicates external entities; it does not make them private or scopeless.",
        "No linkage": "Block-scope names vanish at scope exit; they are not TU- or program-visible.",
    }
    cases = [
        ("namespace-scope 'int counter;' in a header, not static/inline", "External linkage"),
        ("namespace-scope 'static int counter;' in a header", "Internal linkage"),
        ("namespace-scope 'inline int counter;' in a header", "Inline (external, ODR-exempt)"),
        ("function parameter 'int retries' of void connect(int retries)", "No linkage"),
        ("local variable 'int local_count' inside a member function body", "No linkage"),
        ("namespace-scope 'const int limits[] = {...};' in a header (const at namespace scope implies internal linkage)", "Internal linkage"),
        ("an ordinary function definition 'void draw() {}' appearing in one .cpp only", "External linkage"),
        ("'inline constexpr int kMax = 4096;' in a header", "Inline (external, ODR-exempt)"),
    ]
    out = []
    fam(out, Q, "What linkage does {c} have?", pool, expl, why, cases, "medium")
    return out

def _fam_fate(fam, Q):
    pool = ["Link error: multiple definition", "Merged into one entity (COMDAT)", "Works, one definition per TU copy", "Silent ODR-violation UB"]
    expl = {
        "Link error: multiple definition": "Strong duplicate symbols are rejected by the linker - exactly the ODR enforcement you see.",
        "Merged into one entity (COMDAT)": "Weak/inline symbols are deduplicated by the linker into a single instance.",
        "Works, one definition per TU copy": "Internal linkage makes each TU's copy a distinct entity, which is legal.",
        "Silent ODR-violation UB": "Differing definitions of one entity across TUs are ill-formed NDR - no diagnostic, layouts diverge.",
    }
    why = {
        "Link error: multiple definition": "Strong-symbol duplicates are precisely what the linker rejects.",
        "Merged into one entity (COMDAT)": "Merging applies only to weak/inline/template symbols, not strong ones.",
        "Works, one definition per TU copy": "That requires internal linkage; external entities are shared, not per-TU.",
        "Silent ODR-violation UB": "UB requires differing definitions of the same entity; identical strong duplicates error out instead.",
    }
    cases = [
        ("'void helper() {}' (ordinary function) defined in a header included by 3 TUs", "Link error: multiple definition"),
        ("'inline void helper() {}' defined in a header included by 3 TUs", "Merged into one entity (COMDAT)"),
        ("'namespace { void helper() {} }' (anonymous namespace) in a header included by 3 TUs", "Works, one definition per TU copy"),
        ("class Widget defined differently in two TUs via a macro (member type differs)", "Silent ODR-violation UB"),
        ("'int table[] = {1,2,3};' (non-const, non-inline) at namespace scope in a header", "Link error: multiple definition"),
        ("template 'template<class T> T twice(T v){...}' definition in a header, instantiated in 3 TUs", "Merged into one entity (COMDAT)"),
        ("'static int table[] = {1,2,3};' in a header included by 3 TUs", "Works, one definition per TU copy"),
        ("'inline int table[] = {1,2,3};' in a header included by 3 TUs", "Merged into one entity (COMDAT)"),
    ]
    out = []
    fam(out, Q, "Scenario: {c}. What happens at link time?", pool, expl, why, cases, "hard")
    return out

def _fam_cause(fam, Q):
    pool = ["Missing definition at link", "Name lookup failure at compile", "ODR violation (differing definitions)", "Static init order fiasco"]
    expl = {
        "Missing definition at link": "The declaration was visible and calls compiled, but no definition was linked - a linker-stage absence.",
        "Name lookup failure at compile": "No declaration was visible where the name was used; compilation stops before any symbol exists.",
        "ODR violation (differing definitions)": "Two incompatible definitions of one entity slipped past both stages - ill-formed NDR, no diagnostic required.",
        "Static init order fiasco": "Cross-TU dynamic initialization order is unspecified; one object's constructor ran before another existed.",
    }
    why = {
        "Missing definition at link": "A missing definition is a link-stage symptom; lookup succeeded or compilation would have stopped.",
        "Name lookup failure at compile": "Lookup failures are compile-stage; they never reach the linker.",
        "ODR violation (differing definitions)": "ODR violations involve two different definitions, not a missing one or an ordering issue.",
        "Static init order fiasco": "Init-order bugs involve objects that all exist but initialize in the wrong sequence.",
    }
    cases = [
        ("error: undefined reference to `Config::load()'", "Missing definition at link"),
        ("error: 'parse' was not declared in this scope", "Name lookup failure at compile"),
        ("program corrupts memory only when -DUSE_WIDE differs between two TUs", "ODR violation (differing definitions)"),
        ("global registry is empty when a global logger constructor registers itself", "Static init order fiasco"),
        ("undefined reference to `vtable for Plugin'", "Missing definition at link"),
        ("error: 'Logger' has not been declared (missing include)", "Name lookup failure at compile"),
        ("two TUs disagree on sizeof(Widget); objects returned across the boundary corrupt fields", "ODR violation (differing definitions)"),
        ("a global's constructor reads another global that is still zero-initialized", "Static init order fiasco"),
    ]
    out = []
    fam(out, Q, "Symptom: {c}. Most likely root cause?", pool, expl, why, cases, "medium")
    return out

def _fam_stmt(fam, Q):
    pool = ["True", "False", "True only if consistently applied in every TU", "Implementation-defined"]
    expl = {
        "True": "The statement holds unconditionally under the standard's rules.",
        "False": "The statement is simply wrong - the opposite (or no such guarantee) applies.",
        "True only if consistently applied in every TU": "ODR makes cross-TU consistency the programmer's burden; flip it in one TU and behavior is undefined.",
        "Implementation-defined": "The standard allows vendors to choose; correct answers here vary by compiler/ABI.",
    }
    why = {
        "True": "An unconditional truth - no TU-consistency caveat rescues a false claim.",
        "False": "Flatly false statements stay false regardless of consistency or vendor.",
        "True only if consistently applied in every TU": "Consistency matters only where the rules make it matter (ODR-visible definitions).",
        "Implementation-defined": "Vendor latitude covers representation choices, never basic linkage/ordering guarantees.",
    }
    cases = [
        ("Initialization order of globals within one TU follows definition order", "True"),
        ("Link order (order of .o files on the command line) determines cross-TU global initialization order", "False"),
        ("A class layout influenced by a macro must be identical in every TU or the program has UB", "True only if consistently applied in every TU"),
        ("Whether a given compiler mangles names with a leading underscore on this platform", "Implementation-defined"),
        ("Function-local statics initialize thread-safely exactly once (C++11 and later)", "True"),
        ("Inline variables in a header denote distinct instances in each TU", "False"),
        ("Exception ABI (Itanium vs MSVC) is guaranteed identical across all compilers", "False"),
        ("Whether 'int' is 32 bits on this platform is guaranteed by the standard to be always true", "False"),
    ]
    out = []
    fam(out, Q, "Judge the statement: '{c}'.", pool, expl, why, cases, "medium")
    return out

def _hw5(fam, Q):
    return [
Q("extern template class Registry<int>; in a header + explicit instantiation in one .cpp achieves what?", "Suppresses implicit instantiation elsewhere; definitions come from the one TU - smaller build, less bloat", "Makes Registry<int> unusable elsewhere", "Turns the template into a plain class", "Forces inlining at every call site", "extern template says 'definition exists; do not instantiate here.' With an explicit instantiation definition in one TU, others just reference it - a classic compile-time optimization.", "Uses remain legal; they reference the external copy.", "It remains a template instantiation, just not implicitly generated here.", "No local body is generated, so there is nothing to inline.", "hard"),
Q("What is the primary reason template definitions usually live in headers?", "Instantiation is per-TU at compile time from the visible definition; without it the compiler cannot generate specializations", "The linker cannot mangle template names", "Templates are expanded by the preprocessor", "Template bodies are too large for object files", "The compiler pattern-matches the definition against concrete arguments during each TU's compilation. No visible body means no instantiation - hence header definitions or explicit instantiation.", "Instantiation symbols mangle like ordinary symbols.", "Templates are a compiler feature with full type checking, not macro expansion.", "Size is irrelevant; visibility is the constraint.", "medium"),
    ]

def _fam_buildopt(fam, Q):
    pool = ["Faster builds, worse isolation", "Smaller binary, slower link", "Better optimization, more memory", "No measurable effect"]
    expl = {
        "Faster builds, worse isolation": "You trade compile parallelism/isolation for fewer, bigger TUs - classic build-speed techniques move work, they do not delete it.",
        "Smaller binary, slower link": "Link-time deduplication (ICF/COMDAT) can shrink output but costs link time.",
        "Better optimization, more memory": "LTO-style cross-TU optimization improves codegen at the cost of memory/time.",
        "No measurable effect": "Every build option trades something measurable; 'free' options rarely exist.",
    }
    why = {
        "Faster builds, worse isolation": "Throughput gains here come with coupling - they are not 'no effect'.",
        "Smaller binary, slower link": "Shrinking is a link-stage effect, not a compile-isolation trade.",
        "Better optimization, more memory": "That describes LTO, not TU-merging build tricks.",
        "No measurable effect": "These techniques exist because the effects are measurable.",
    }
    cases = [
        ("Unity/jumbobuilds merging many .cpp files into a few TUs", "Faster builds, worse isolation"),
        ("Using precompiled headers for stable system headers", "Faster builds, worse isolation"),
        ("Enabling identical-code folding at link (e.g. --icf=all)", "Smaller binary, slower link"),
        ("Enabling LTO (-flto) for release builds", "Better optimization, more memory"),
        ("Splitting huge TUs to restore incremental rebuilds", "Faster builds, worse isolation"),
        ("Link-time symbol stripping of unused COMDAT copies", "Smaller binary, slower link"),
    ]
    out = []
    fam(out, Q, "Technique: {c}. Its primary trade-off is:", pool, expl, why, cases, "easy")
    return out

def _fam_diag(fam, Q):
    pool = ["Compile-time error", "Link-time error", "Runtime failure/UB", "No error - well-formed"]
    expl = {
        "Compile-time error": "Detected in the TU where the declaration is seen; no object code is produced.",
        "Link-time error": "Each TU compiled fine; the failure appears only when symbols are merged.",
        "Runtime failure/UB": "Builds and links cleanly; behavior is wrong or crashes at execution.",
        "No error - well-formed": "The construct is legal and defined; expectations of an error are the trap.",
    }
    why = {
        "Compile-time error": "Compile detects it before linking could ever run.",
        "Link-time error": "Link errors presuppose successful compilation of every TU.",
        "Runtime failure/UB": "Runtime failure presupposes successful compile and link.",
        "No error - well-formed": "Well-formed programs produce no diagnostic at any stage.",
    }
    cases = [
        ("calling an undeclared function 'frobnicate()'", "Compile-time error"),
        ("calling declared-but-never-defined 'frobnicate()'", "Link-time error"),
        ("two TUs with different sizeof(Widget) exchanging Widget objects", "Runtime failure/UB"),
        ("identical 'void f(int);' declarations in two TUs, one definition", "No error - well-formed"),
        ("using a variable before its declaration in the same function", "Compile-time error"),
        ("ordinary (non-inline) function defined in a header included by 2 TUs", "Link-time error"),
        ("dereferencing a dangling pointer returned by a freed allocation", "Runtime failure/UB"),
        ("an inline function defined in a header included by 5 TUs", "No error - well-formed"),
    ]
    out = []
    fam(out, Q, "Scenario: {c}. Outcome?", pool, expl, why, cases, "medium")
    return out

def _fam_init(fam, Q):
    pool = ["Constant initialization", "Thread-safe dynamic (magic static)", "Dynamic, order unspecified across TUs", "Zero initialization only"]
    expl = {
        "Constant initialization": "Initialized by a constant expression before any dynamic initialization; safe to read during other globals' construction.",
        "Thread-safe dynamic (magic static)": "Function-local statics initialize lazily, exactly once, thread-safely (C++11).",
        "Dynamic, order unspecified across TUs": "Constructor runs before main; cross-TU sequencing is unspecified - the fiasco zone.",
        "Zero initialization only": "Storage is zeroed; no constructor or user code runs (trivial types).",
    }
    why = {
        "Constant initialization": "Constant init needs a constant expression; runtime constructors do not qualify.",
        "Thread-safe dynamic (magic static)": "Magic statics are function-local; namespace-scope objects do not get this treatment.",
        "Dynamic, order unspecified across TUs": "Unspecifed-order dynamic init is namespace-scope behavior, not function-local.",
        "Zero initialization only": "Zero-init alone applies to trivially-initialized storage, not objects with constructors.",
    }
    cases = [
        ("'constexpr int kMaxNodes = 4096;' at namespace scope", "Constant initialization"),
        ("'static Logger& log() { static Logger l; return l; }'", "Thread-safe dynamic (magic static)"),
        ("'Registry g_registry;' (user-provided ctor) at namespace scope in a.cpp", "Dynamic, order unspecified across TUs"),
        ("'int g_error_code;' at namespace scope (trivial type, no initializer)", "Zero initialization only"),
        ("'inline constexpr std::size_t kBuf = 8192;' in a header", "Constant initialization"),
        ("'static Cache& cache() { static Cache c; return c; }'", "Thread-safe dynamic (magic static)"),
        ("'Config g_config = load_config();' at namespace scope", "Dynamic, order unspecified across TUs"),
        ("'double g_gain_db;' namespace-scope, default-initialized POD", "Zero initialization only"),
    ]
    out = []
    fam(out, Q, "Object: {c}. How is it initialized?", pool, expl, why, cases, "hard")
    return out

def _hw6(fam, Q):
    return [
Q("Program built fine yesterday; today 'undefined reference' appears although no source changed. Likely cause?", "Build graph changed: a .cpp dropped from the target, a library lost from the link line, or a stale object masked the missing definition until a clean build", "Headers retroactively changed meaning", "The linker randomly drops symbols", "Undefined references appear only after source edits", "Link inputs are part of the program definition. A removed source, renamed target, or broken cache changes what the linker sees even when sources are untouched - clean builds are the diagnostic.", "Headers do not change on their own; check build inputs first.", "Linkers are deterministic given identical inputs.", "Input changes (files, flags, libraries) suffice; source edits are not required.", "medium"),
Q("Why can two .cpp files both define 'static int helper()' without a clash?", "Internal linkage: each is a distinct TU-private entity with its own (mangled, local) identity", "The linker merges them as COMDAT", "static at file scope is ignored by the linker", "They are actually the same function shared program-wide", "static (and anonymous namespaces) give internal linkage. Symbols are local to their TU; no cross-TU identity exists to clash.", "COMDAT merging is for inline/template external entities.", "static is honored precisely by making the symbol TU-local.", "Internal linkage means the opposite: separate entities per TU.", "easy"),
Q("'const int kLimit = 10;' at namespace scope in a header included by 4 TUs: how many objects?", "4 - one per TU (namespace-scope const has internal linkage unless extern/inline)", "1 shared program-wide", "0: constants are folded away everywhere, always", "Link error: multiple definition", "Namespace-scope const/constexpr (pre-C++17 inline rules) have internal linkage by default: each TU owns a copy. Add inline (or extern) for a single shared object.", "External sharing requires inline/extern; plain const is TU-private.", "Oversized or address-taken constants still materialize storage per TU.", "Internal linkage avoids duplicates legally - no link error.", "medium"),
Q("A header guard '#pragma once' vs include guards: any semantic difference?", "Both prevent re-inclusion per TU; #pragma once relies on file identity (path/inode) - guards are pure preprocessor logic. Header guards are the portable, explicit mechanism", "#pragma once is standard C++ and guards are obsolete", "Guards expand macros; #pragma once does not touch the file", "They behave identically in all edge cases, including symlinked/copied headers", "Guards: each #ifndef checks a macro - works everywhere, and also protects against textually different copies. #pragma once: compiler remembers the file; symlinks to the same file via different paths can double-include on some compilers.", "#pragma once is a widespread extension, not standard C++.", "Neither changes macro semantics beyond inclusion control.", "Path aliasing is exactly where the two mechanisms diverge.", "easy"),
Q("Library built with GCC, client with MSVC, both 'extern \"C\" int add(int,int)'. Links?", "No: calling conventions/ABI and runtime libraries differ across toolchains despite matching C symbols; C linkage solves naming, not ABI compatibility", "Yes: extern \"C\" guarantees full ABI compatibility", "Only if both use -O2", "Only the mangling differs; everything else matches", "Language linkage fixes symbol naming only. Stack discipline, register passing, struct layout, exception and RTTI models are ABI - cross-compiler object mixing is unsupported.", "extern \"C\" is necessary but nowhere near sufficient for ABI mixing.", "Optimization level is irrelevant to ABI compatibility.", "More than mangling differs: calling convention and type layouts too.", "hard"),
Q("What does 'weak symbol' buy you for inline functions that strong symbols cannot?", "Multiple identical definitions can coexist during linking and be merged into one instance (COMDAT deduplication)", "The function may be left undefined without error", "It can be replaced at runtime by any other definition", "It runs before main() automatically", "Weak/COMDAT symbols let every TU emit its copy; the linker keeps one. Undefined-tolerant and runtime-swappable describe other mechanisms (weak-undefined, PLT interposition).", "Weak-undefined behavior is a different feature (null if absent).", "Interposition is a dynamic-linking property, not COMDAT merging.", "Pre-main execution is .init_array behavior, unrelated to weak symbols.", "medium"),
    ]

def _hw7(fam, Q):
    return [
Q("Function-local static initializer throws on first access. Second access?", "Initializer retried from scratch; no partially-built object is ever observed", "Program terminates via std::terminate", "Static left permanently poisoned; touching it is UB", "A default-constructed placeholder is returned", "Throwing means initialization never completed, so the guard stays clear and next access retries. The object becomes observable only after successful construction.", "Termination is for noexcept violations/destructor throws, not this.", "No object exists to poison; retry is specified behavior.", "No placeholder is substituted; construction re-runs.", "hard"),
Q("Two TUs define 'inline int counter = 0;'. &counter from each TU?", "Identical address - one merged instance program-wide (that's the inline-variable guarantee)", "Different per TU, like static", "Link error: multiple definition", "One per shared library", "Inline variables are a single entity: COMDAT merging yields one address everywhere - why they replaced header-global hacks.", "Per-TU copies describe internal linkage (static/const).", "Inline definitions are ODR-exempt; duplication is legal.", "Merging is program-wide at static link time.", "medium"),
Q("Why do ODR violations emit no diagnostic (NDR)?", "Linker matches symbols by name only; it cannot compare class definitions inside TUs", "The standard forbids ODR diagnostics", "Compilers deliberately hide ODR errors", "ODR violations are well-defined behavior", "Ill-formed, no diagnostic required: nothing compares definitions across TUs; names match, linking succeeds, layouts silently diverge.", "NDR means not required, not forbidden - LTO tools catch some.", "Separate compilation simply lacks the information.", "ODR violations are UB by definition, just undiagnosed.", "hard"),
Q("Header guarded by #ifndef WIDGET_H; included twice in one TU (directly + via another header). Result?", "Second inclusion is a no-op: guard macro already defined, declarations seen once", "Compile error: redefinition of Widget", "Two distinct Widget classes per TU", "Link error: multiple definition of methods", "Include guards make re-inclusion idempotent within a TU - declarations appear exactly once, their entire purpose.", "Unguarded double inclusion would redefine - guards prevent it.", "Preprocessing suppresses the second splice entirely.", "Out-of-line methods still have one definition per TU.", "easy"),
    ]

def _hw8(fam, Q):
    return [
Q("Static archive placed BEFORE the objects needing it: 'g++ -lfoo main.o'. Classic result?", "Undefined references: single-pass archive scanning only resolves symbols undefined at the point the archive is seen - libraries go after their users", "Order never matters for static libraries", "Linker sorts archives alphabetically", "Archives are rescanned to fixpoint automatically", "Traditional linkers scan archives left-to-right once, pulling members only for currently-undefined symbols. Put libraries after dependents (or wrap in --start-group).", "Order matters precisely because archives are not revisited.", "No alphabetical reordering occurs.", "Fixpoint rescanning requires explicit groups.", "medium"),
Q(".so exports plain 'foo'; client expects C++ '_Z3fooi'. Outcome?", "Undefined symbol for the mangled name: resolution is exact-name matching across the boundary", "Silently calls the wrong function", "Linker strips parameter encoding automatically", "Runtime overload dispatch picks closest match", "Symbol resolution is exact. Different mangling means a different symbol and an undefined-reference error, however similar the source looks.", "Exact-match failure errors; no near-match fallback exists.", "No stripping or fuzzy matching in symbol resolution.", "Overload resolution is compile-time only.", "easy"),
Q("Why does -O2 'break' init-order code that worked at -O0?", "Cross-TU order was always unspecified; optimization merely changes which unspecified order you happen to get", "Optimizers deliberately reorder global constructors", "Unspecified order becomes defined at -O2", "Static initialization is exempt from optimization", "Unspecified is not deterministic: any valid order may change with flags or link layout. Code depending on it was always broken, just luckier before.", "Constructors are not reordered vs spec - no order was promised.", "Higher optimization grants no new guarantees.", "Order is a language property, not a codegen detail.", "medium"),
Q("Anonymous namespace in a header: 'namespace { int calls = 0; }', included by 2 TUs. Effect?", "Each TU owns its own 'calls' (internal linkage); TU1's increments are invisible in TU2", "One shared counter merged by linker", "Link error: multiple definition", "Variable discarded as unused in both TUs", "Anonymous namespaces confer internal linkage - distinct entities per TU. Header counters there are a classic 'why doesn't it count?' bug.", "Merging requires inline/external weak symbols.", "Internal linkage makes duplication legal.", "Used variables are emitted; privacy is the issue.", "medium"),
    ]

# >>NEXT<<
QUESTIONS = build("t01", [_hw1, _hw2, _hw3, _hw4, _fam_stages, _fam_linkage, _fam_fate, _fam_cause, _fam_stmt, _hw5, _fam_buildopt, _fam_diag, _fam_init, _hw6, _hw7, _hw8])
