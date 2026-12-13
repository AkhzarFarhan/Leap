# t03: Pointers and References -- lifetimes, dangling, const, arithmetic
from qhelp import make, family, build, part

def _hw1(fam, Q):
    return [
Q("const int* p = &x; int* q = const_cast<int*>(p); *q = 5; x was declared 'int x = 1;' (non-const originally). Result?", "Well-defined: const_cast away from a pointee that was never const is legal; x becomes 5", "UB: cast-away-const is always illegal", "Compile error: cannot cast away constness", "Works, but x's const object is now corrupt", "Modifying through a cast-away pointer is UB only if the underlying object is genuinely const. Here x is a plain int viewed constly, so writing through q is defined.", "const_cast itself is legal; UB comes from writing to a truly-const object.", "const_cast exists precisely to perform this operation.", "x is not a const object; nothing is corrupted.", "hard"),
Q("int* p = new int(7); int& r = *p; delete p; print r;", "UB: use-after-free - the reference dangles exactly like the pointer would", "Prints 7: references keep objects alive", "Compile error: cannot use r after delete p", "Prints garbage but defined (implementation-defined)", "References are aliases, not owners: they extend no lifetime. After delete, r names dead storage; reading it is UB (and ASan will flag it).", "References confer no lifetime extension - that is shared_ptr's job.", "The compiler cannot track manual delete across references.", "Reading dead storage is UB, not merely implementation-defined.", "medium"),
Q("const char* s = \"hello\"; s[0] = 'H';", "UB: string literals are const char arrays; writing through them is undefined", "Works fine, modifies the literal", "Compile error: cannot index a literal", "Writes to a copy-on-write page, safely", "s[0] modifies a const object (string literals have type const char[N]). Behavior is UB in practice - segfault or silent corruption.", "Literals live in read-only storage; writes are UB.", "Indexing is legal; the write is the problem.", "No copy-on-write semantics exist for literals.", "medium"),
Q("void f(int& r) {} int&& m = 3; f(m);", "Compile error: m is an lvalue (named rvalue reference is an lvalue), cannot bind to int&", "Binds fine: m is an rvalue reference so it can bind", "Binds fine: rvalue references convert to lvalue references", "Runtime error: dangling reference", "Once named, a variable (even of rvalue-reference type) is an lvalue expression. Binding it to int& is illegal - which is exactly why std::move exists.", "Value category of an expression depends on naming, not declared type.", "No implicit conversion exists between ref types here.", "Failure is at compile time, not runtime.", "medium"),
Q("int arr[5]; int* p = arr; p + 5 == &arr[5]: dereferencing p+5?", "p+5 is legal to form/compare (one-past-the-end) but dereferencing it is UB", "Dereferencing one-past-the-end is fine, reads 0", "Forming p+5 is already UB", "p+5 wraps to &arr[0] by pointer modulo", "Pointers may address [arr, arr+5]: the one-past-the-end pointer must exist for iteration, but it does not point at an element - dereference is UB.", "One-past-the-end holds no element value.", "Formation/comparison is explicitly permitted.", "No modulo semantics for pointers.", "medium"),
Q("const int x = 42; const int* p = &x; int* q = (int*)p; *q = 1;", "UB: x is genuinely const; writing through q is undefined (compiler may have folded reads of x to 42)", "Well-defined: cast hides constness legally", "Compile error in modern C++", "Defined: writes update the constant, reads see 1", "Modifying a const object is UB (C++ [dcl.type.cv]). Compilers aggressively constant-fold reads of x to 42, so the write may be invisible or catastrophic.", "Casts do not change the object's constness, only the view.", "C-style casts compile fine; the UB is at runtime.", "Constant folding defeats the naive expectation.", "hard"),
    ]

def _hw2(fam, Q):
    return [
Q("int* p = nullptr; bool ok = (p == nullptr); ok?", "true", "false: nullptr != null", "UB: comparing null", "Compile error: nullptr comparison", "nullptr is the null pointer literal; equality with nullptr is the idiomatic null check.", "nullptr equals itself.", "Comparison is defined.", "Legal and idiomatic.", "easy"),
Q("void f(int* p) { p = new int(5); } int* q = nullptr; f(q); *q?", "UB/crash: f rebinds its local copy; q still null - classic pass-by-pointer-value trap", "5: pointer reseat propagates", "nullptr: f works on a copy, q unchanged - deref is UB", "Compile error", "f takes the pointer by value: assigning inside f changes only f's parameter. q is still nullptr; *q is UB. Pass int*& if reseating must propagate.", "Pointer parameters are copies; reseating does not propagate.", "Same bug restated correctly: q is null, deref UB.", "Compiles fine; logic fails.", "medium"),
Q("int a[3] = {1,2,3}; int* p = a + 3; p - a == ?", "3 (one-past-the-end is formable; difference counts elements)", "UB merely forming a+3", "2 (last valid index)", "Undefined pointer value", "Pointer subtraction between pointers into (or one past) the same array is defined: a+3 minus a is 3.", "Formation of one-past-the-end is legal.", "3 is the element count offset.", "Well-defined.", "easy"),
Q("const int* p; int* q = p; compiles?", "No: cannot drop pointee-const implicitly; need const_cast (with justification) or keep const", "Yes: const is advisory", "Yes, but writing through q is UB unless obj non-const... compile ok", "Only in C++20", "Implicit conversion may ADD pointee const (int* -> const int*) but never remove it. int* q = p is ill-formed.", "const removal is never implicit.", "Illegal at compile time.", "No version permits implicit const-drop.", "medium"),
Q("int* p = const_cast<int*>(&ci) where ci is const int obj; *p = 9;", "UB: genuinely const object modified", "Defined: cast makes it mutable", "Works, ci reads 9 next", "Compile error now", "const_cast changes the view, not the object. Writing to a truly const object is UB; compilers may constant-fold reads to the original value.", "Casts do not un-const the object.", "Folding may hide the write.", "Compiles fine; UB is runtime.", "hard"),
Q("std::string_view sv = get_string(); // get_string returns std::string by value; use sv later", "Dangling view: the temporary string died at end of full-expression; sv points nowhere", "Safe: views keep objects alive", "Safe if sv is const", "UB only if get_string is moved", "string_view is a non-owning pointer+length. Binding it to a temporary's buffer dangles immediately. Owning storage must outlive the view.", "Views never extend lifetime.", "const changes nothing about ownership.", "Return-by-value temporary dies regardless.", "hard"),
Q("int x = 5; int& r = x; int* p = &r; *p == 5 and p == &x?", "Both true: &r is &x (references have no separate address)", "p is a copy of x's address numerically equal but distinct", "&r differs from &x (reference has its own slot)", "p == &x is implementation-defined", "References are aliases: &r yields x's address. (Taking & of a reference is defined to yield the referent's address.)", "Alias semantics: same address.", "References occupy no required storage of their own.", "Specified to be equal.", "medium"),
Q("'int&& r = 42;' r usable in scope? Lifetime?", "Yes: temporary bound to rvalue reference is lifetime-extended to r's scope", "No: binds die at semicolon", "Copies 42 into r", "Dangling immediately", "Direct binding of a temporary to a reference variable extends lifetime to the reference's scope - same rule as const int& (with the usual exceptions via function returns/indirection).", "Extension applies to direct binding.", "References alias; no copy.", "Not dangling within scope.", "medium"),
    ]

def _hw3(fam, Q):
    return [
Q("int arr[] = {10,20,30}; int* p = arr; *(p++) == ? and p now points where?", "10; p points at arr[1] (postfix returns old value, then advances)", "20; p at arr[1]", "10; p at arr[2] (prefix semantics)", "UB: pointer increment on array decay", "Postfix ++ yields the pre-increment value (arr[0]=10) and advances p to arr[1].", "Postfix returns old value.", "Prefix would yield 20 semantics through *++p.", "Pointer arithmetic on decayed arrays is defined.", "easy"),
Q("const int* const p = &x; Which operations are legal?", "Reading x through p; reseating p is illegal", "Reseating p; writing through p both illegal", "Writing through p is legal; reseating illegal", "Both reseating and writing legal", "const int* const: pointee const (no write through p) AND pointer const (no reseat). Only reads are legal.", "Pointer is top-level const: no reseat.", "Pointee const forbids writes.", "Both consts apply here.", "medium"),
Q("int* p; int** pp = &p; **pp = 7 after *pp = new int;", "Valid double-dereference idiom: *pp reseats p, **pp writes the int", "Compile error: triple indirection", "UB: double pointer to new", "pp reseats p's storage address", "int** pp points at p; *pp is p (int*); **pp is the int. Reseating and writing both work.", "Standard pointer-to-pointer mechanics.", "Defined heap allocation.", "pp holds &p; *pp is p itself.", "easy"),
Q("void g(const int& r) { sink(r); } calling g with a temporary int: lifetime during g?", "Temporary lives for the full call (destroyed after the full-expression containing the call)", "Dies immediately at call entry", "Extended to program end", "Copied into r's storage", "A temporary bound to a function-parameter reference lives until the end of the full-expression containing the call - long enough for g to use it, no extension beyond.", "Parameter-bound temporaries live through the call.", "Scope is the call's full-expression, not program.", "References alias the temporary.", "medium"),
Q("const Widget& wr = make_widget(); wr used after a { Widget tmp; } block that called make_widget() internally?", "wr's temporary (from the outer call) is extended to wr's scope - still alive; inner block's temporaries are unrelated", "Dangles: nested temporaries kill outer ones", "Extended only if make_widget returns const&", "UB: returning by value to const&", "Each temporary is independent; the outer one bound directly to wr is extended to wr's scope regardless of inner blocks.", "Inner lifetimes don't affect outer extension.", "Extension depends on direct binding, not return type constness.", "Return-by-value to const& is the canonical extended case.", "hard"),
Q("int* p = new int[10]; delete p; correct?", "UB: array new requires delete[] (mismatched delete is UB)", "Fine: delete frees arrays too", "Fine if elements are trivial... still UB formally", "Compile error", "new T[N] must pair with delete[] T. Mismatched deallocation is UB (trivial types often 'work' by luck).", "delete[] is required for arrays.", "Even trivial types: formally UB.", "Compiles; UB at runtime.", "medium"),
Q("class Node { Node* next; }; Node* n = new Node; n->next = n; delete n; leak/UAF?", "delete frees n; n->next dangles but nothing leaks (the cycle was freed with n) - no leak, but any other alias dangles", "Leaks: self-cycle never freed", "Double-free: cycle visited twice", "Compile error", "delete n destroys the single allocation; n->next == n is just a dangling self-pointer value, not a second owner. Leaks need unreachable allocations, not cycles in raw pointers.", "Raw delete frees exactly that allocation.", "No traversal/refcount without smart pointers.", "Legal construction.", "medium"),
Q("auto&& fwd(T&& x) { return x; } called with lvalue: return category?", "lvalue (named variable x is an lvalue regardless of forwarding-ref deduction)", "xvalue (it's a forwarding reference)", "prvalue", "Dangling always", "Returning x by name yields an lvalue. To forward category you must return static_cast<T&&>(x) / std::forward<T>(x). Forgetting this is the classic forwarding bug.", "Named entities are lvalues.", "Forwarding requires explicit cast/forward.", "Defined here (not dangling by itself).", "hard"),
    ]

def _hw4(fam, Q):
    return [
Q("int* p = &x; p = nullptr; x still accessible via?", "No - you lost the only handle to x (unless another name/pointer exists); x itself is fine, just unreachable through p", "x is freed when p is nulled", "x becomes dangling", "Compile error", "Reseating a pointer never frees the pointee; it just forgets it. If p was the sole owner, the object leaks (for heap) or is simply unreachable (for locals with other names).", "Pointers are handles, not owners.", "Locals need not be freed.", "Legal assignment.", "easy"),
Q("const int& cr = local_int(); // returns int by value; use cr after statement", "Valid within cr's scope (lifetime extension)", "Dangles immediately", "Valid only if local_int returns const&", "Valid until program end", "Direct binding to const& extends the temporary to cr's scope. (No extension if returned through another reference variable or member.)", "Extension applies to direct binding.", "Extension is scope-bound (this case) regardless of return constness.", "Not program-wide.", "medium"),
Q("T* q = p + n; where p points into array A and q lands in unrelated object B: pointer arithmetic?", "UB: arithmetic is defined only within (or one past) a single array/object", "Defined: pointer math is address math", "Defined if q is never dereferenced", "Implementation-defined", "Forming pointers outside the originating array (except one-past-end) is UB, even without dereference - optimizers assume in-bounds.", "Address arithmetic on foreign pointers is UB in C++ abstract machine.", "Even forming q is UB here.", "Not merely impl-defined; outside-array formation is UB.", "hard"),
Q("void h(int* p) { *p = 1; } int x; h(&x); x == 1 and h(nullptr) UB?", "x becomes 1; h(nullptr) dereferences null = UB", "x unchanged (pointer copy)", "h(nullptr) is safe no-op", "Compile error for h(nullptr)", "Pointers pass by value but point at shared storage: *p writes x. Dereferencing nullptr is UB.", "Writes through pointee propagate.", "Null deref is UB, not no-op.", "Compiles; runtime UB.", "easy"),
Q("int& operator[](size_t i) on a member returning reference: returning ref to member vs by value - lifetime trap?", "Returning member by reference is safe while the container lives; returning local by value is safe too (copy) - dangle arises if you return ref to a LOCAL/temp", "Returning by value always dangles", "Returning member ref always dangles", "References never dangle", "Dangling arises specifically from storing/referencing temporaries: return-ref-to-local is the bug; member refs and value returns are both fine (different reasons).", "Value return copies - safe, just costly.", "Member refs live with the container.", "Return-ref-to-local is the canonical dangle.", "medium"),
Q("char buf[64]; char* p = buf; std::strcpy(p, \"hello\"); fine? And strcpy(p, longer_than_63)?", "First fine; second overflows the buffer = UB (buffer overflow)", "Both fine: strcpy checks bounds", "First UB (arrays decay unsafely)", "Overflow truncates safely", "strcpy has no bounds checking; writing past buf's end corrupts adjacent storage - UB. Use strncpy/snprintf/std::string.", "strcpy never checks capacity.", "Decay is defined; strcpy writes are the issue.", "Overflow is UB, not truncation.", "medium"),
Q("std::span<int> sp{arr}; sp.data() after arr goes out of scope?", "Dangling view: span does not extend arr's lifetime", "Safe: span copies elements", "arr outlives span automatically", "Compile error: span needs owning container", "span is pointer+size over external storage; scope exit kills arr, span dangles.", "Views are non-owning - no copy or lifetime link occurs.", "The span merely records pointer+size; arr's scope exit is unaffected.", "Compiles fine; dangling is a runtime lifetime error.", "medium"),
Q("int* p = new int; delete p; p == nullptr after? (double-delete check)", "p still holds the old (now dangling) address - delete does not null the pointer", "p becomes nullptr automatically", "p becomes UB to compare", "delete clears p - double delete safe", "delete frees storage; the variable still holds the bit pattern. Double-delete is UB; set p = nullptr manually if needed.", "delete does not modify the pointer variable.", "Comparison is defined (value unspecified-ish but comparable).", "Double delete is UB; manual nulling is the idiom.", "medium"),
    ]

def _fam_bind(fam, Q):
    pool = ["Binds to int& (lvalue)", "Binds only to const int&", "Binds only to int&& (rvalue ref)", "Ill-formed / binds to nothing"]
    expl = {
        "Binds to int& (lvalue)": "Lvalue expressions bind to T& and const T& (and int&& via const? no - lvalues don't bind int&&). Named variables are lvalues.",
        "Binds only to const int&": "Rvalues that are not castable bind to const& only (cannot bind T&).",
        "Binds only to int&& (rvalue ref)": "Prvalues/xvalues bind rvalue references (and const&).",
        "Ill-formed / binds to nothing": "Mismatched categories (e.g. lvalue to int&&) are ill-formed.",
    }
    why = {
        "Binds to int& (lvalue)": "Only true lvalues bind mutable lvalue references.",
        "Binds only to const int&": "Non-const lvalue binding requires an lvalue; pure rvalues cannot.",
        "Binds only to int&& (rvalue ref)": "Rvalue refs never bind lvalues.",
        "Ill-formed / binds to nothing": "Legal expression categories always bind somewhere; ill-formed cases are category mismatches.",
    }
    cases = [
        ("expression 'x' (named int variable)", "Binds to int& (lvalue)"),
        ("expression '42' (literal)", "Binds only to const int&"),
        ("expression 'std::move(x)'", "Binds only to int&& (rvalue ref)"),
        ("expression 'm' where m is an int&& parameter (named = lvalue)", "Binds to int& (lvalue)"),
        ("expression '*p' (deref)", "Binds to int& (lvalue)"),
        ("expression 'make_int()' returning int by value", "Binds only to const int&"),
        ("expression 'a[3]' (subscript)", "Binds to int& (lvalue)"),
        ("expression 'static_cast<int&&>(x)'", "Binds only to int&& (rvalue ref)"),
    ]
    out = []
    fam(out, Q, "Binding: {c}. It binds:", pool, expl, why, cases, "medium")
    return out

def _fam_const(fam, Q):
    pool = ["Legal (reads only)", "Legal (reads and writes)", "Compile error (ill-formed)", "UB (compiles, undefined)"]
    expl = {
        "Legal (reads only)": "The const view permits reading the pointee; no operation modifies a const object.",
        "Legal (reads and writes)": "The underlying object is non-const and access is through a non-const view: fully defined.",
        "Compile error (ill-formed)": "Dropping const implicitly, or modifying through a const view, is rejected at compile time.",
        "UB (compiles, undefined)": "The code compiles only because a cast hid constness/lifetime; the standard imposes no requirements.",
    }
    why = {
        "Legal (reads only)": "Reads through a const view are the intended, legal use.",
        "Legal (reads and writes)": "Non-const objects through non-const views may be read and written freely.",
        "Compile error (ill-formed)": "Implicit const-removal/mutation is ill-formed; casts are the only (dangerous) escape.",
        "UB (compiles, undefined)": "UB cannot be promised any outcome, however it 'works' in practice.",
    }
    cases = [
        ("reading *p where p is const int*", "Legal (reads only)"),
        ("writing *p where p is int* to a plain int", "Legal (reads and writes)"),
        ("int* q = p; where p is const int*", "Compile error (ill-formed)"),
        ("*const_cast<int*>(&ci) = 9; where ci is a genuinely const int", "UB (compiles, undefined)"),
        ("reading r where r is const int&", "Legal (reads only)"),
        ("int& r = ci; where ci is const int", "Compile error (ill-formed)"),
        ("*const_cast<int*>(&x) = 9; where x is a plain (non-const) int", "Legal (reads and writes)"),
        ("((char*)\"hello\")[0] = 'H'; (writing a string literal)", "UB (compiles, undefined)"),
        ("++p; where p is const int* const", "Compile error (ill-formed)"),
        ("++*p; where p is const int*", "Compile error (ill-formed)"),
        ("p += 1; where p is const int* (pointer itself non-const)", "Legal (reads only)"),
        ("*p = 5; where p is int* const (pointee non-const)", "Legal (reads and writes)"),
        ("int** pp = &pc; where pc is const int*", "Compile error (ill-formed)"),
        ("*p reads after delete p (dangling)", "UB (compiles, undefined)"),
        ("reading *p where p is int* const", "Legal (reads only)"),
        ("reseating p where p is int* (plain pointer variable)", "Legal (reads and writes)"),
    ]
    out = []
    fam(out, Q, "Classify: {c}.", pool, expl, why, cases, "hard")
    return out

def _fam_life(fam, Q):
    pool = ["Automatic (stack)", "Dynamic (heap)", "Static storage", "Thread storage (thread_local)"]
    expl = {
        "Automatic (stack)": "Block-scope object: created on entry, destroyed at scope exit; address must not escape its lifetime.",
        "Dynamic (heap)": "Allocated by new/malloc: lifetime begins at allocation, ends only at explicit delete/free.",
        "Static storage": "Namespace-scope or static local: exists for the whole program; zero-initialized before dynamic init.",
        "Thread storage (thread_local)": "One instance per thread: initialized per thread, destroyed at thread exit.",
    }
    why = {
        "Automatic (stack)": "Automatics die with their block; they are not heap, static, or per-thread.",
        "Dynamic (heap)": "Heap objects persist until explicitly freed, independent of scopes.",
        "Static storage": "Program-lifetime storage is neither stack-per-block nor heap-by-new.",
        "Thread storage (thread_local)": "thread_local is per-thread static storage, distinct from both plain static and automatic.",
    }
    cases = [
        ("local 'int retries = 3;' inside a function", "Automatic (stack)"),
        ("'auto node = std::make_unique<Node>();'", "Dynamic (heap)"),
        ("global 'int g_error_code;'", "Static storage"),
        ("'thread_local int scratch;'", "Thread storage (thread_local)"),
        ("parameter 'void f(int level)''s level", "Automatic (stack)"),
        ("'int* p = new int(5);'", "Dynamic (heap)"),
        ("'static int call_count;' inside a function (block static)", "Static storage"),
        ("'static thread_local Cache tls_cache;'", "Thread storage (thread_local)"),
        ("range-for variable 'for (auto& item : vec)' item", "Automatic (stack)"),
        ("'char* buf = (char*)malloc(1024);'", "Dynamic (heap)"),
        ("namespace-scope 'constexpr int kMax = 4096;'", "Static storage"),
        ("function-local 'static thread_local int counter;'", "Thread storage (thread_local)"),
    ]
    out = []
    fam(out, Q, "Storage duration of {c} is:", pool, expl, why, cases, "easy")
    return out

def _fam_arith(fam, Q):
    pool = ["Well-defined pointer arithmetic", "UB (out-of-bounds arithmetic/deref)", "Compile-time error", "Implementation-defined result"]
    expl = {
        "Well-defined pointer arithmetic": "Within the originating array, or one-past-the-end: fully specified.",
        "UB (out-of-bounds arithmetic/deref)": "Outside the originating array (or dereferencing one-past-end): no requirements imposed.",
        "Compile-time error": "Ill-formed operation rejected by the compiler.",
        "Implementation-defined result": "Vendor-chosen and documented; may vary, but not UB.",
    }
    why = {
        "Well-defined pointer arithmetic": "In-bounds arithmetic is specified; count it on it.",
        "UB (out-of-bounds arithmetic/deref)": "Out-of-bounds formation/dereference is UB even if addresses 'look' fine.",
        "Compile-time error": "These operations are legal spellings; failure is at runtime, not compile time.",
        "Implementation-defined result": "Pointer arithmetic within bounds is fully defined, not vendor latitude.",
    }
    cases = [
        ("int a[5]; a+4 (last element)", "Well-defined pointer arithmetic"),
        ("int a[5]; a+6 (past one-past-end)", "UB (out-of-bounds arithmetic/deref)"),
        ("int a[5]; *(a+5) (dereference one-past-end)", "UB (out-of-bounds arithmetic/deref)"),
        ("int a[5]; int* p = a+5; p == a+5", "Well-defined pointer arithmetic"),
        ("pointers p,q into same array; q-p", "Well-defined pointer arithmetic"),
        ("pointers into different arrays; q-p", "UB (out-of-bounds arithmetic/deref)"),
        ("int* p = nullptr; p+1", "UB (out-of-bounds arithmetic/deref)"),
        ("int a[5]; a-1 (before first element)", "UB (out-of-bounds arithmetic/deref)"),
        ("int* p; p == nullptr comparison only", "Well-defined pointer arithmetic"),
        ("dereferencing a one-past-end pointer for comparison of addresses only (no deref)", "Well-defined pointer arithmetic"),
        ("int a[5]; a[5] read", "UB (out-of-bounds arithmetic/deref)"),
        ("std::span<int> s{a}; &s[size] formed (one past end)", "Well-defined pointer arithmetic"),
    ]
    cases[6] = ("int* p = nullptr; p + 1", "UB (out-of-bounds arithmetic/deref)")
    cases[9] = ("comparing (a+5) == one_past_end pointer without dereferencing", "Well-defined pointer arithmetic")
    out = []
    fam(out, Q, "Classify: {c} is:", pool, expl, why, cases, "medium")
    return out

def _hw5(fam, Q):
    return [
Q("int* p = new int{42}; int*& rp = p; rp = nullptr; delete p (now null)? delete nullptr is?", "Safe no-op: delete nullptr does nothing; but the allocation leaked (p overwritten)", "UB: delete nullptr", "double-free", "Frees the 42 (p still aliases)", "delete nullptr is defined as no-op. The leak: rp=nullptr overwrote the only handle - use unique_ptr or do not reseat owners.", "delete nullptr is specified safe.", "No double-free - null delete is no-op.", "Overwriting p discards the address; the allocation leaks.", "medium"),
Q("void sink(int&&); int x; sink(x) compiles?", "No: lvalue x cannot bind to int&&", "Yes: xvalue cast implied", "Yes, x is copied", "Only with std::move", "Binding an lvalue to an rvalue reference is ill-formed. std::move(x) performs the cast.", "No implicit lvalue-to-rvalue-ref conversion.", "No copy occurs for references.", "std::move(x) is required.", "easy"),
Q("const char* find(const char* s, char c) returning pointer into s; caller must ensure?", "s (and its buffer) outlives any use of the returned pointer - classic view lifetime contract", "Nothing: pointers extend lifetimes", "Only c must outlive", "Return value is a copy", "Returned pointers/iterators/views alias the source buffer; the source must outlive every use. Document or use owning/indexed APIs.", "Pointers never extend lifetimes.", "c is a value, irrelevant to buffer lifetime.", "Pointer returned, not a copy.", "medium"),
Q("int arr[3] = {1,2,3}; std::swap(arr[0], arr[2]); arr == ?", "{3,2,1} (references swap values, not addresses)", "{1,2,3} (swap reseats references - impossible)", "UB: swapping references", "Compile error: array element references", "swap exchanges the referred-to values; references themselves cannot be reseated, so element values exchange.", "Value swap via references is defined.", "References are not reseatable - that is why swap works on values.", "Legal and common.", "medium"),
Q("Widget* w = get_widget(); Widget& r = *w; delete w; print(r.name())?", "UB: r dangles after delete (use-after-free)", "Safe: reference keeps w alive", "Prints name: object copied into r", "Compile error", "r aliases the freed object; any use is UB (ASan catches). References extend no lifetime.", "References are aliases, not owners.", "No copy is made.", "Compiles; UB at runtime.", "medium"),
Q("'int* p = &x; int** pp = &p; *pp = &y; x via p == ?'", "p now points at y; x unchanged (pp reseats p itself)", "x becomes y's value copied", "Both p and x point at y", "Compile error", "pp = &p, so *pp is p (the variable). Assigning &y reseats p. x is untouched.", "Pointer-to-pointer reseats the inner pointer.", "Only p changes.", "Defined mechanics.", "easy"),
Q("auto& get_slot() { static int slot = 0; return slot; } thread-safe first call across threads?", "Yes: function-local static init is thread-safe (magic statics, C++11)", "Data race on first initialization", "Each thread gets its own slot", "UB without mutex", "Block-scope static initialization is guarded since C++11. (Per-thread would need thread_local.)", "Guarded initialization.", "Plain static is program-wide (one slot).", "No manual mutex needed for init itself.", "medium"),
Q("std::string_view sv{\"abc\"}; sv.remove_prefix(1); sv == \"bc\"?", "true: view adjusts pointer+size, no mutation of storage", "false: remove_prefix copies", "UB: mutating a literal view", "sv becomes empty", "string_view operations adjust the view (pointer/length) only; underlying storage untouched. \"bc\" is correct.", "Views are windows, not copies.", "No storage mutation occurs.", "remove_prefix(1) drops one char.", "easy"),
    ]

def _hw6(fam, Q):
    return [
Q("int* p = new int[3]{1,2,3}; delete[] p; then p[0] read?", "UB: use-after-free (p dangles; p[0] reads freed storage)", "Reads 1 (storage intact until reuse)", "Compile error", "Reads 0 (delete zeroes)", "delete[] frees; p is dangling. Reading is UB however lucky the bytes look.", "Freed storage may be reused anytime.", "Compiles; runtime UB.", "delete does not zero memory.", "medium"),
Q("const int& cref = temp_widget().count; // member of temporary returned by value", "Dangling: lifetime extension does NOT apply through member access on a temporary", "Extended to cref's scope (safe)", "UB only if count is modified", "Safe: members extend too", "Extension applies only when the temporary binds directly to the reference. temp_widget().count binds to a subobject - the temporary dies at full-expression end.", "Member binding does not extend.", "Modification irrelevant; lifetime already ended.", "No extension through members.", "hard"),
Q("'void f(int (&arr)[10]);' vs 'void f(int* arr);' called with int[5]?", "Array-reference version rejects size 5 at compile time; pointer version accepts any size (and decays)", "Both reject size 5", "Both accept; size checked at runtime", "Reference version copies the array", "int(&)[10] encodes size in the type - passing int[5] is ill-formed. Raw pointers forget size on decay.", "Size-aware reference checking is compile-time.", "No runtime size check exists for pointers.", "References alias; no copy.", "medium"),
Q("int x = 5; const int* p = &x; const_cast<int&>(*p) = 6; x == ?", "6: x was never const; cast-away write is defined", "5 (const prevents the write)", "UB", "Compile error", "Writing through a cast-away view is defined when the underlying object is non-const. Constness of the view is irrelevant to the object's mutability.", "Object's own constness governs.", "Defined here.", "Legal cast idiom with justification.", "medium"),
Q("std::vector<int> v{1,2,3}; int* p = v.data(); v.push_back(4); *p?", "p may dangle: push_back can reallocate storage (use-after-free risk); p itself is indeterminate to use", "p safely points at new storage", "Reallocation copies p's target automatically", "Compile error: data() misuse", "Container growth invalidates pointers/iterators. p still holds the old address, now freed. Capture after mutation or use indices.", "Invalidation on reallocation is the rule.", "Pointers are plain values; no tracking.", "Legal call; lifetime is the issue.", "hard"),
Q("'int& r = *new int(9);' long-term plan?", "Leak + alias to heap int; r valid until program end (never deleted) - leak by design", "Dangles at scope exit (stack)", "r copies 9", "Compile error: *new int is prvalue", "*new int yields an lvalue (the heap object) binding to r forever; nothing ever deletes it - a deliberate leak pattern only in contrived code.", "Heap lifetime is manual.", "References alias; no copy.", "Dereference of new is an lvalue expression.", "medium"),
Q("bool is_null(const int* p) { return p == nullptr; } is_null(nullptr) && is_null(&x)?", "true && false = false", "UB comparing", "true && true (non-null ref equals null?)", "Compile error", "nullptr equals nullptr; &x is a valid address, not null. Straightforward pointer comparison.", "Null comparison is defined.", "&x != nullptr for live x.", "Legal code.", "easy"),
Q("'const std::string& name() const;' returning member ref: invalidation risk?", "Dangling risk if the object is reassigned/moved-from or destroyed while callers hold the ref - standard aliasing contract", "Never dangles: const ref is safe", "Dangles immediately (temporary)", "Copy made internally for safety", "Returned member refs alias the object; mutation/destruction of the owner invalidates them. No temporaries are involved in the typical member-ref case.", "Member refs alias owner storage.", "Temporaries are not involved for member returns.", "No hidden copy protects callers.", "medium"),
    ]

def _hw7(fam, Q):
    return [
Q("int* p = &x; p++; (p now past x) dereference?", "UB unless x is element 0 of an array (p must be incremented within its array)", "Reads next int after x", "Defined: sequential stack layout", "Compile error", "Pointer increment is array-relative; for a lone scalar there is no next element - p++ leaves the array, dereference UB.", "Scalars are arrays of one; +1 is one-past-end only.", "Stack adjacency is not a language array.", "Compiles; runtime UB.", "medium"),
Q("void f(int p[10]) - parameter type decay.", "int* - array parameters decay to pointers; size 10 is ignored (documentation only)", "int(&)[10] reference", "Copies 10 ints", "Compile error without size", "Array function parameters adjust to pointers. int p[10] and int* p are the same type; the 10 is a comment, not a constraint.", "Decay happens for parameters too.", "No copy - pointer passed.", "Size optional; still decays.", "easy"),
Q("char* s = \"abc\"; s++; *s == 'b' and s[-1] == 'a'?", "Both true (pointer into literal array; reading is fine, writing would UB)", "s[-1] UB formation", "*s UB (literal)", "Both UB", "Reading a string literal's characters via pointer arithmetic within bounds is defined; only mutation is UB. s[-1] with s at 'b' points at 'a', in-bounds.", "Reads are legal; writes are not.", "In-bounds negative offset from 'b' is within the array.", "Only writes to literals are UB.", "medium"),
Q("int* p = nullptr; if (p) {} else {} branch?", "else: null pointer converts to false", "if: nullptr truthy", "UB: testing null", "Compile error", "Null pointer -> false in contextual bool conversion. p==nullptr is the explicit form.", "Null is falsy.", "Defined conversion.", "Legal idiom.", "easy"),
Q("Widget** pp = &pw; **pp mutates pw's pointee; *pp = new Widget reseats pw.", "Correct pointer-to-pointer mechanics", "Compile error", "UB double indirection", "pp copies pw", "pp aliases pw (the pointer variable). *pp is pw; **pp is the pointee. Both reseat and pointee-write work as spelled.", "Standard indirection.", "Defined.", "pp aliases pw; no copy.", "easy"),
Q("std::span<int> sp{vec}; vec.clear(); sp.size() / sp.data() use?", "sp now dangles into cleared storage: data() UB to dereference; size() still reports old count (stale view)", "sp auto-updates size", "clear() extends spans", "Compile error at clear()", "clear() destroys elements (storage may persist but elements are dead); the view's recorded size/data are stale pointers - UB to use.", "Views do not track container mutations.", "Elements are dead; dereference UB.", "Compiles; lifetime bug.", "hard"),
    ]

# >>NEXT<<
QUESTIONS = build("t03", [_hw1, _hw2, _hw3, _hw4, _fam_bind, _fam_const, _fam_life, _fam_arith, _hw5, _hw6, _hw7])