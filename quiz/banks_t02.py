# t02: Objects, Types and Values -- conversions, promotions, overflow, categories
from qhelp import make, family, build, part

def _hw1(fam, Q):
    return [
Q("unsigned char a = 200, b = 100; unsigned char c = a + b; What is stored (assuming 8-bit)?", "44 (300 mod 256) - the arithmetic promotes to int first, then wraps on conversion back to unsigned char", "Compression/UB flag", "300 (overflow into a wider hidden type)", "-44 (signed interpretation)", "a+b is computed in int (300), then converted to unsigned char modulo 256 = 44. Unsigned wrap is defined; the surprise is the promotion happens before the wrap.", "No UB: unsigned overflow and narrowing conversion to unsigned are defined (modulo).", "The result type of the operands is int, but assigning to unsigned char truncates to 8 bits.", "44 as unsigned char arithmetic; reinterpretation as signed is a different operation.", "medium"),
Q("signed overflow: int x = INT_MAX; int y = x + 1; Behavior?", "Undefined behavior - optimizer may assume it never happens", "Wraps to INT_MIN guaranteed", "Clamps to INT_MAX", "Throws std::overflow_error", "Signed integer overflow is UB in C++ (unlike unsigned). Optimizers exploit the assumption to delete checks and reorder code.", "Wrap-around is guaranteed only for unsigned types; C++20 fixed two's-complement representation, not overflow.", "No clamping semantics exist for built-in +. ", "Built-in arithmetic never throws.", "medium"),
Q("uint16_t a = 60000, b = 10000; bool ok = (a + b) > 65000; a+b is int (70000) so ok is?", "true - operands promote to int, no wrap occurs in the comparison", "false - 16-bit wrap gives 4464", "UB: unsigned-short overflow", "Implementation-defined result", "Integer promotion widens uint16_t to int before arithmetic. The sum 70000 fits int, so the comparison is against the true value - usually the opposite of what the '16-bit' intuition expects.", "Wrap would occur only if the arithmetic were done in uint16_t, which promotion prevents.", "Promotion to int is defined; no UB.", "The promotion rules are fully specified here.", "medium"),
Q("'unsigned u = 5; if (u > -1) {}' - is the branch taken?", "No (dead branch): -1 converts to a huge unsigned, so u > huge is false", "Yes: -1 is less than any positive u", "UB: signed/unsigned comparison", "Yes: usual arithmetic conversions keep -1 signed", "With one unsigned operand, the signed operand converts to unsigned: -1 becomes UINT_MAX. 5 > UINT_MAX is false. This is the classic unsigned-comparison trap.", "Usual arithmetic conversions convert to the unsigned type when ranks allow.", "Well-defined (if surprising), not UB.", "Conversion direction is toward unsigned here, not preserving signedness.", "hard"),
Q("double d = 0.1; float f = d; float g = 0.1f; f == g?", "Not guaranteed equal - and typically not: double 0.1 rounds differently than float 0.1; comparison promotes f to double", "Always equal: both are '0.1'", "UB: double-to-float conversion", "Equal because float has more precision headroom", "0.1 is inexact in binary; rounding to float vs double gives different values. Comparing promotes the float back to double, exposing the difference. Never compare floats for equality against decimal literals casually.", "Different roundings of the same decimal generally differ.", "Conversion is defined (implementation-rounded), not UB.", "float has LESS precision; the premise is backwards.", "medium"),
Q("int i = 42; auto&& ref = i; auto&& rref = 42; types of ref/rref and binding?", "ref is an lvalue reference (lvalue input), rref is an rvalue reference (rvalue input) - deduced per value category", "Both are rvalue references", "Both are lvalue references", "ref is dangling; rref is UB", "Universal references deduce lvalue-ness from the argument: lvalues bind lvalue refs, rvalues bind rvalue refs. This is the foundation of perfect forwarding.", "Forwarding references are not always rvalue references.", "An rvalue argument cannot deduce an lvalue reference for auto&&.", "Both bindings are perfectly legal and common.", "hard"),
    ]

def _hw2(fam, Q):
    return [
Q("std::vector<bool> vb{true, false}; auto& r = vb[0]; type of r?", "Proxy reference (std::_Bit_reference), NOT bool& - the famous vector<bool> specialization", "bool& bound directly to the element", "bool (a copy)", "const bool&", "vector<bool> packs bits; operator[] cannot return a real bool&, so it returns a proxy class that masquerades as a reference. &vb[0] is not bool*, auto deduces the proxy - a perennial trap.", "No bool& exists for a packed bit.", "auto& deduces the proxy type, not its target.", "The proxy is mutable regardless of const speculation.", "hard"),
Q("int i = 3.99; value of i?", "3 - floating-to-integral truncates toward zero", "4 (rounds to nearest)", "UB: fractional conversion", "3.99 stored approximately", "Conversion from double to int discards the fraction (truncation toward zero), provided the value fits; 3.99 -> 3. Negative values also truncate toward zero (-3.99 -> -3).", "Rounding never happens implicitly; only truncation.", "Defined when in range; only out-of-range conversion is UB.", "An int cannot hold 3.99; the fraction is discarded.", "easy"),
Q("unsigned int u = -1; (32-bit unsigned) value?", "UINT_MAX (4294967295) - modulo 2^32 conversion is defined for unsigned", "UB: negative to unsigned", "-1 reinterpreted, same bits but UB to read", "0-1 is a compile error", "Converting a negative signed value to unsigned adds 2^N until in range: -1 -> UINT_MAX. Fully defined for unsigned destinations.", "Unsigned conversion is defined modulo 2^N.", "Bit pattern is identical here, and the operation is defined anyway.", "-1 is a legal constant expression for conversion.", "easy"),
Q("int x = -8; int y = x >> 2; (C++20) value?", "-2 - right shift of negative is arithmetic since C++20 (sign-extending)", "Implementation-defined historically, now -2", "UB always", "Logical shift: huge positive", "C++20 mandates arithmetic right shift for signed negatives: -8 >> 2 = -2. Pre-C++20 it was implementation-defined (in practice arithmetic).", "C++20 removed the implementation-defined latitude.", "Negative right shift is not UB.", "Logical shift describes unsigned operands.", "medium"),
Q("auto v = 1 / 2; decltype and value?", "int, value 0 - integer division truncates", "double 0.5", "float 0.5f", "Compile error: ambiguous literal", "Both operands are int literals, so usual arithmetic conversions yield int and 1/2 = 0. Write 1/2.0 for floating division.", "No floating promotion occurs between two ints.", "No float involved anywhere.", "Integer literals divide as integers.", "easy"),
Q("float a = 0.1f, b = 0.2f; a + b == 0.3f?", "False in general - binary floating point cannot represent these decimals exactly; equality tests on floats are unreliable", "True: decimal addition is exact", "UB: float addition", "True only at -O0", "0.1, 0.2, 0.3 are all inexact in binary; the rounded sum need not equal the rounded 0.3f. Compare with an epsilon or use exact representations.", "Decimal-exactness intuition fails in binary FP.", "Float addition is defined (IEEE rounding), not UB.", "Optimization level does not fix representability.", "medium"),
Q("double nan = std::numeric_limits<double>::quiet_NaN(); nan == nan?", "False - NaN compares unequal to everything, including itself (the only x != x value)", "True: identical bits compare equal", "UB: comparing NaN", "Implementation-defined per platform", "IEEE NaN is unordered: == is false, != is true, all relational comparisons false. x != x is the classic NaN test.", "Bit identity does not imply ordered equality for NaN.", "NaN comparisons are defined (result false).", "The rule is specified by IEEE 754 as adopted by C++.", "medium"),
Q("const int& r = 42; r is usable after the declaration because:", "Lifetime extension: a temporary bound to a const& (directly, not via indirection) lives until r's scope ends", "42 becomes a static object", "r copies the value into its own storage", "Temporaries always live until program end", "Binding a temporary to a const reference extends its lifetime to the reference's scope. The extension does not apply through function returns, member subobjects, or a second reference copy chain.", "No static promotion occurs; lifetime is scope-bound.", "References alias the original temporary storage.", "Unbound temporaries die at end of full-expression.", "hard"),
    ]

def _hw3(fam, Q):
    return [
Q("bool x = true; bool y = false; (x + y) type/value in an integer context?", "int, value 1 - bools promote to int in arithmetic", "bool, value true (same bits)", "Compile error: bool arithmetic illegal", "UB: bool overflow", "Integral promotion converts bool to int (0/1) before arithmetic. x+y is int 1; assigning back to bool converts nonzero to true.", "bools promote; bool+bool is int arithmetic, not bit logic.", "Arithmetic on bools is explicitly allowed via promotion.", "Promotion prevents any overflow.", "easy"),
Q("char c = 'A'; int n = c + 1; n == ?", "66 ('B') - char is integral, promotes to int", "'B' as character literal", "UB: char arithmetic", "66 only if char is signed", "char participates in integral promotions like other integer types; 'A'+1 is int 66 regardless of char signedness (two's complement doesn't matter here).", "The result is an int value, printable as 'B' via cast.", "Integral arithmetic on char is defined.", "Signedness of char is implementation-defined but irrelevant to this sum.", "easy"),
Q("int a[3] = {}; a[3] value / read of a[3]?", "Reading a[3] is UB (out of bounds) even though storage was value-initialized to zeros within bounds", "a[3] reads 0: the array decays to 4 slots", "0: {} pads the array to a safe size", "Compile error: index 3 out of declared range at compile time in all cases", "a[3] is the one-past-the-end position: formable, zoned zero within [0,3), but dereferencing/reading it is UB.", "The array has exactly 3 elements; index 3 is outside.", "Zero-fill applies to elements, not beyond them.", "Bounds are runtime-checked at best; this compiles and then UBs.", "medium"),
Q("long long big = 9007199254740993LL; double d = big; (long long)d == big?", "false - double's 53-bit mantissa cannot represent 2^53+1; it rounds to 2^53", "true: conversion is exact enough", "UB: narrowing conversion", "true on x86-64 specifically", "Integers above 2^53 lose low bits in double. The round-trip changes the value: precision loss is silent and defined (round-to-nearest).", "53 bits of mantissa < 54 needed bits here.", "Conversion is defined, lossy - not UB.", "Ex86-64 follows IEEE exactly; loss is inherent.", "hard"),
Q("sizeof(int) == sizeof(unsigned int). Guaranteed?", "Yes - corresponding signed/unsigned pairs have the same size and alignment (and since C++20 same representation)", "No: unsigned is usually larger", "True only on MSVC", "Implementation-defined per compiler vendor whim", "The standard pairs signed and unsigned types of the same rank with equal size/alignment; C++20 adds identical value representation (modulo).", "Rank pairing guarantees size equality.", "Guaranteed by the standard, not a vendor.", "Not vendor whim - a language requirement.", "medium"),
Q("int i = 0; bool r = (i++ == 0) && (i++ == 1); i afterwards?", "2: both increments execute because the first comparison is true (short-circuit only skips on false)", "1: second increment is short-circuited away", "0: both are sequenced but rolled back", "UB: unsequenced increments", "&& evaluates left, then right only if left is true. i++==0 (i becomes 1), then i++==1 (i becomes 2). The comma/sequence points make this fully defined.", "Short-circuit skips the right side only when left is false.", "No rollback concept exists.", "Sequencing between operands of && is guaranteed.", "medium"),
Q("double x = 1e308 * 10.0; x is?", "inf - overflow to infinity per IEEE 754 (defined for floating-point)", "UB: floating overflow", "Clamps to DBL_MAX", "Implementation-defined garbage", "Floating overflow produces infinity, a defined IEEE result. Only integer signed overflow is UB.", "IEEE overflow is defined, not UB.", "No clamping semantics exist.", "Inf is specified behavior.", "easy"),
Q("std::string s = \"hello\"; auto c = s[0]; decltype(c)?", "char (a copy) - actually operator[] returns char&, but 'auto c' (no &) deduces char by value", "char& aliasing s's storage", "const char&", "const char*", "auto strips references/cv unless you write auto&. c is an independent char copy; mutating c does not change s.", "auto (without &) always deduces by value.", "operator[] on mutable string returns char&, but auto decays.", "A character, not a pointer.", "medium"),
    ]

def _fam_result(fam, Q):
    pool = ["int", "unsigned int", "long long", "double"]
    expl = {
        "int": "Integral promotion/usual conversions land on int (or the operands already are int).",
        "unsigned int": "An unsigned operand of equal/higher rank converts the other side to unsigned.",
        "long long": "A long long operand dominates usual arithmetic conversions.",
        "double": "A floating operand converts the expression to floating-point.",
    }
    why = {
        "int": "Nothing promotes to a wider/floating type here; int is the usual-conversions result.",
        "unsigned int": "No unsigned operand participates, so no unsigned conversion occurs.",
        "long long": "No long long operand participates at this rank.",
        "double": "No floating operand participates.",
    }
    cases = [
        "'unsigned char a; short b; a + b'",
        "'unsigned a; int b; a + b'",
        "'long long a; int b; a + b'",
        "'int a; double b; a + b'",
        "'bool a; char b; a + b'",
        "'unsigned a; short b; a + b'",
        "'int a; long long b; a + b'",
        "'float a; double b; a + b'",
    ]
    cases[3] = ("'int a; double b; a + b'", "double")
    cases[5] = ("'unsigned a; short b; a + b'", "unsigned int")
    cases[6] = ("'int a; long long b; a + b'", "long long")
    out = []
    fam(out, Q, "Result type: {c}?", pool, expl, why, cases, "medium")
    return out

def _hw4(fam, Q):
    return [
Q("int a = 2147483647; int b = a + 1; with -fwrapv: result and standard status?", "INT_MIN in practice with -fwrapv, but still UB per standard - the flag changes codegen, not the language rule", "INT_MIN and now defined by the flag", "Clamped to INT_MAX", "Compile error without -fwrapv", "-fwrapv makes the compiler emit wrapping arithmetic; the program remains UB in standard terms, which matters for portability and optimizer assumptions elsewhere.", "Flags do not amend the standard; UB remains UB formally.", "No clamping semantics exist.", "Overflow compiles fine; it is runtime UB.", "hard"),
Q("double d = 5e308; int i = (int)d; (out of int range)", "UB: floating-to-integral conversion out of range is undefined behavior", "Truncates to INT_MAX (clamps)", "Wraps modulo 2^32", "Implementation-defined saturation", "If the truncated value cannot fit in int, behavior is undefined - unlike unsigned conversion modulo. Check ranges before casting floats to ints.", "No clamping guarantee exists.", "Modulo applies to integer->unsigned, not float->int.", "Not merely implementation-defined: it is UB.", "medium"),
Q("std::int32_t x = -5; unsigned comparison: x < 3u ?", "x converts to unsigned (huge), so comparison is false", "true: -5 < 3 mathematically", "UB: mixed-sign comparison", "Compiler warns but result is true", "Usual arithmetic conversions with unsigned int on one side convert the signed operand to unsigned: -5 becomes 2^32-5, greater than 3.", "Mathematical intuition fails under usual conversions.", "Mixed-sign comparison is defined (with -Wsign-compare warnings).", "The converted comparison yields false, not true.", "medium"),
Q("char32_t c = U'x'; std::is_same_v<decltype(c + 0), char32_t>?", "false - c promotes to int (integral promotion: int can represent all char32_t values, so it promotes to int)", "true: arithmetic preserves char32_t", "Compile error: char32_t arithmetic illegal", "true only with -funsigned-char", "Integral promotion: char32_t (like other char types) promotes to int because int represents all its values. Result type is int.", "Arithmetic result type is the promoted type, not operand type.", "char32_t arithmetic is legal via promotion.", "Char signedness flag is irrelevant (char32_t is unsigned-ish fixed).", "hard"),
Q("float f = 16777217.0f; int i = (int)f; (2^24+1)", "16777216 - float cannot represent 2^24+1 (needs 25 bits), rounds to 2^24", "16777217 exactly", "UB: precision loss", "16777218 (rounds up always)", "Float has 24-bit mantissa; 2^24+1 rounds to nearest representable = 2^24. Conversion back yields the rounded value.", "Mantissa limits representable integers to 2^24.", "Precision loss is defined rounding, not UB.", "Round-to-nearest-even picks 2^24 here.", "medium"),
Q("auto&& r = get_temp(); where get_temp returns prvalue Widget by value. Lifetime of the temporary?", "Extended to r's scope (bound directly to forwarding reference in this declaration)", "Dies at end of full-expression (no extension for &&)", "Copied into r's own storage", "Lives until program end (static)", "A temporary bound directly to a reference (including auto&& deducing rvalue ref) extends its lifetime to the reference's scope - the same rule as const&.", "Direct binding does extend (unlike through another function).", "References alias; no copy is made.", "Extension is scope-bound, not program-wide.", "medium"),
    ]

def _fam_conv(fam, Q):
    pool = ["Well-defined (specific value)", "UB", "Implementation-defined", "Compile-time error"]
    expl = {
        "Well-defined (specific value)": "The standard fully determines the result; this is the trustworthy case.",
        "UB": "No requirements are imposed; optimizers may assume it never happens.",
        "Implementation-defined": "The standard allows vendors to choose and document; portable code must not depend on which.",
        "Compile-time error": "Rejected during compilation; no program is ever produced.",
    }
    why = {
        "Well-defined (specific value)": "Specified conversions (unsigned modulo, truncation) have definite results.",
        "UB": "UB cannot be relied on for any specific value, however it 'usually' behaves.",
        "Implementation-defined": "Vendor choice means the value varies; it is still not UB or a compile error.",
        "Compile-time error": "These are runtime conversions, not ill-formed constructs.",
    }
    cases = [
        "'unsigned char c = 300;' (modulo conversion)",
        "'int i = INT_MAX; ++i;' (signed overflow)",
        "'int i = -8 >> 1;' (pre-C++20: implementation-defined shift)",
        "'double d = 1e308 * 10.0;' (floating overflow to inf)",
        "'unsigned u = -1;' (modulo conversion)",
        "'int i = 2500000000.0;' (floating-to-int out of range)",
        "'char c = 200;' (plain char: signedness/value implementation-defined)",
        "'int x{1.5};' (narrowing in list-initialization)",
    ]
    cases[2] = ("'int i = -8 >> 1;' (pre-C++20)", "Implementation-defined")
    cases[4] = ("'unsigned u = -1;'", "Well-defined (specific value)")
    cases[6] = ("'char c = 200;'", "Implementation-defined")
    cases[7] = ("'int x{1.5};' (narrowing)", "Compile-time error")
    out = []
    fam(out, Q, "Classify: {c}. Result is:", pool, expl, why, cases, "hard")
    return out

def _fam_cat(fam, Q):
    pool = ["lvalue", "xvalue", "prvalue", "glvalue-but-not-lvalue?"]
    expl = {
        "lvalue": "A glvalue naming an object/function with identity: variable names, *p, a[i], s.member.",
        "xvalue": "An xprvalue: std::move(x) - expiring object, identity preserved, 'about to die' semantics.",
        "prvalue": "A pure rvalue computed afresh: literals, function returns by value, a+b temporaries.",
        "glvalue-but-not-lvalue?": "No primary category fits: glvalues are exactly lvalues or xvalues, and prvalues are rvalues.",
    }
    why = {
        "lvalue": "lvalues have identity and are not expiring; they bind to T&.",
        "xvalue": "xvalues come from std::move/casts; they bind to T&&.",
        "prvalue": "prvalues are computed results; they initialize objects rather than naming them.",
        "glvalue-but-not-lvalue?": "The taxonomy has glvalue = lvalue union xvalue; there is no fourth primary bucket.",
    }
    cases = [
        ("expression 'x' (named int variable)", "lvalue"),
        ("expression 'std::move(x)'", "xvalue"),
        ("expression '42' (int literal)", "prvalue"),
        ("expression '*p' where p is int*", "lvalue"),
        ("expression 'a[2]' where a is int[]", "lvalue"),
        ("expression 'make_widget()' returning by value", "prvalue"),
        ("expression 'x + y' (built-in arithmetic)", "prvalue"),
        ("expression 'static_cast<Widget&&>(w)'", "xvalue"),
    ]
    out = []
    fam(out, Q, "Value category of {c} is:", pool, expl, why, cases, "medium")
    return out

def _hw5(fam, Q):
    return [
Q("int i = 0; int j = i++ + i++; (unsequenced increments) - result?", "UB: two unsequenced modifications of i in one full-expression", "i becomes 2, j is 1 (left-to-right)", "i becomes 2, j is 2", "Implementation-defined interleaving", "Both the reads and writes of i in i++ + i++ are unsequenced relative to each other - classic UB since C++11 sequenced-before rules. Typical fixes: sequence them explicitly.", "Evaluation order of + operands is unspecified+unsequenced for side effects.", "No deterministic pair (i,j) is guaranteed.", "Unsequenced side effects on one scalar are UB, not impl-defined.", "medium"),
Q("consteval int sq(int x) { return x*x; } int a = sq(3); a is computed when?", "At compile time - consteval forces immediate (constant) evaluation at the call site", "At runtime on first call, cached thereafter", "At link time", "Only when optimized", "consteval is C++20 'immediate function': every call must be a constant expression (or immediate invocation). sq(3) must fold at compile time or fail to compile.", "No runtime call exists for consteval calls.", "Link time is too late; evaluation is compile-time.", "Optimization cannot defer an ill-formed non-constant call.", "medium"),
Q("constexpr int f() { return 42; } int x = f(); is f() necessarily constant-folded?", "No: constexpr means it CAN be evaluated in constant expressions; a runtime call is permitted", "Yes: constexpr always folds", "Only with -O2", "Never: constexpr defers to runtime", "constexpr marks possibility, consteval mandates it. int x = f(); may run at runtime (and often does fold as an optimization, but is not required to).", "constexpr != consteval.", "Folding is an optimization choice, independent of -O2 presence.", "Runtime evaluation is fully permitted.", "easy"),
Q("int arr[4] = {1,2}; values of arr[2], arr[3]?", "0, 0 (value-initialized remainder)", "Indeterminate garbage", "Compile error: partial aggregate init", "1, 2 (repeated)", "Aggregate initialization with fewer initializers value-initializes the remaining elements (zero for scalars).", "Partial init is legal and zero-fills.", "Specifically defined zeros, not garbage.", "No repetition semantics exist.", "easy"),
Q("struct T { explicit T(int); }; which of these compile? T a = 5;  T b(5);  T c{5};", "Only b and c: explicit blocks copy-initialization (T a = 5) but permits direct-init and list-init", "All three compile", "Only b: list-init also rejects explicit ctors", "None: explicit ctors are banned from initialization", "explicit prevents implicit conversion contexts (copy-init, return-by-value conversion) while allowing direct and list initialization, where intent is explicit.", "All-three would negate explicit's purpose.", "List-init is direct initialization - allowed with explicit.", "Explicit ctors exist precisely to be called directly.", "medium"),
Q("enum class Color { Red }; Color c = Red; compiles?", "No: scoped enums require qualification Color::Red; unscoped access is ill-formed", "Yes: enumerators inject into scope", "Yes, with a warning", "Only inside member functions", "enum class is strongly scoped: enumerators are members of the enum type and must be qualified. This prevents name pollution - the main reason to prefer enum class.", "Only unscoped enums inject enumerators.", "Ill-formed, not merely warned.", "No contextual exemption exists.", "easy"),
    ]

def _fam_stmt(fam, Q):
    pool = ["True", "False", "True only if consistently applied in every TU", "Implementation-defined"]
    expl = {
        "True": "Holds unconditionally under the standard.",
        "False": "Simply wrong - the opposite (or no such rule) applies.",
        "True only if consistently applied in every TU": "ODR makes cross-TU consistency your burden; flip it in one TU and behavior is undefined.",
        "Implementation-defined": "Vendor choice permitted and documented; results vary by compiler/platform.",
    }
    why = {
        "True": "An unconditional truth leaves no room for caveats.",
        "False": "Flatly false claims stay false regardless of consistency or vendor.",
        "True only if consistently applied in every TU": "Consistency matters only for ODR-visible definitions.",
        "Implementation-defined": "Vendor latitude covers representation, not basic semantic guarantees.",
    }
    cases = [
        ("'Unsigned overflow wraps modulo 2^N (defined)'", "True"),
        ("'Signed overflow wraps to the negative value'", "False"),
        ("'Class layout from a macro must match in every TU'", "True only if consistently applied in every TU"),
        ("'plain char signedness'", "Implementation-defined"),
        ("'sizeof(char) == 1'", "True"),
        ("'long is 64 bits on every platform'", "False"),
        ("'sizeof(int) == sizeof(unsigned int)'", "True"),
        ("'right-shift of negative is arithmetic on all platforms (C++20)'", "True"),
    ]
    out = []
    fam(out, Q, "Judge: {c}.", pool, expl, why, cases, "medium")
    return out

def _fam_ub(fam, Q):
    pool = ["Undefined behavior", "Well-defined", "Implementation-defined", "Compile-time error"]
    expl = {
        "Undefined behavior": "No requirements imposed; optimizers may assume it never happens.",
        "Well-defined": "Fully specified result; portable to rely on.",
        "Implementation-defined": "Vendor-chosen and documented; may vary, but not UB.",
        "Compile-time error": "Ill-formed; rejected by the compiler.",
    }
    why = {
        "Undefined behavior": "UB cannot be promised any particular outcome.",
        "Well-defined": "Standard-specified behavior with a definite result.",
        "Implementation-defined": "Behavior is defined per-implementation, not free-floating UB.",
        "Compile-time error": "Runtime constructs like these compile and then behave (or UB).",
    }
    cases = [
        ("signed overflow INT_MAX+1", "Undefined behavior"),
        ("unsigned overflow UINT_MAX+1u", "Well-defined"),
        ("dereferencing a null pointer", "Undefined behavior"),
        ("reading an uninitialized automatic int", "Undefined behavior"),
        ("'char c = 200;'", "Implementation-defined"),
        ("integer division by zero", "Undefined behavior"),
        ("converting -1 to unsigned", "Well-defined"),
        ("'int x{1.5};'", "Compile-time error"),
    ]
    out = []
    fam(out, Q, "Classify: {c} is:", pool, expl, why, cases, "medium")
    return out

def _hw6(fam, Q):
    return [
Q("std::uint32_t a = 4000000000u; std::uint32_t b = a + 100000000u; b == ?", "4100000000u (no wrap: sum is below 2^32 = 4294967296)", "Wraps to a small number (if it overflowed)", "UB: unsigned overflow", "Clamps to UINT_MAX", "4,000,000,000 + 100,000,000 = 4,100,000,000 < 2^32, so no wrap. (Had it exceeded 2^32-1, unsigned wrap modulo 2^32 is defined, unlike signed.)", "No wrap occurs here - the sum fits.", "Unsigned overflow is defined modulo 2^N, not UB.", "No clamping semantics exist.", "easy"),
Q("double d = 0.5; int i = (int)(d + 0.5); (d+0.5 == 1.0)", "1 - truncation toward zero of 1.0", "2 (rounds .5 up twice)", "UB: float-to-int", "0 (truncates .5 away)", "0.5+0.5 = 1.0 exactly; conversion truncates to 1. Careful: (int)(0.5) alone would be 0.", "No rounding: truncates.", "Defined when in range.", "The .5 was already consumed by the addition.", "easy"),
Q("std::size_t n = 3; auto m = n - 5; value/type?", "Huge size_t (2^64-5): unsigned wrap, well-defined", "Signed -2", "UB: negative size", "Compile error: size_t arithmetic", "size_t is unsigned; 3-5 wraps modulo 2^64. Classic acceptance bug when comparing against lengths.", "size_t arithmetic stays unsigned.", "Unsigned wrap is defined.", "size_t arithmetic is legal.", "medium"),
Q("bool b = 257; b == true?", "true: conversion to bool maps any nonzero value to true", "false: 257 truncated to 8 bits would still be nonzero - same trap", "UB: bool range violation", "Compile error: narrowing to bool", "Conversion to bool maps zero to false and any nonzero value to true, so 257 becomes true. Copy-initialization bool b = 257; is unconditionally legal.", "Nonzero is true, full stop.", "Conversion to bool is defined.", "Copy-initialization bool b = 257; is legal.", "easy"),
Q("auto x = 'a'; decltype(x)?", "char", "int (promoted)", "const char", "wchar_t", "A character literal has type char (unlike C where it's int). auto deduces char; promotion happens only in arithmetic.", "Literals have char type in C++.", "Promotion is contextual, not the literal's type.", "No const involved - deduced type is plain char.", "easy"),
Q("int i = 5; double d = i / 2; d == ?", "2.0 - division in int (2), then converted", "2.5", "UB: mixing int/double", "Compile error: int assignment to double", "i/2 is int division (2), converted to double 2.0. Write i/2.0 for 2.5. The classic 'why is my average truncated' bug.", "Integer division precedes conversion.", "Mixed arithmetic promotes to double - but here both operands are int.", "int converts to double freely.", "easy"),
    ]

def _hw7(fam, Q):
    return [
Q("'int i = 2147483648;' (literal one past INT_MAX on 32-bit int)", "Type long (or wider): decimal literals pick the first fitting signed type, so no overflow", "UB: literal overflow", "Compile error always", "Wraps to INT_MIN", "Integer literal typing chooses the smallest standard type that fits (int, long, long long...). 2147483648 becomes long. Hex literals may become unsigned instead - a subtle difference.", "Literal typing prevents overflow by widening.", "It compiles as long.", "No wrap: a wider type is chosen.", "medium"),
Q("0xFFFFFFFF literal type (32-bit int/long platform)", "unsigned int (hex literals try unsigned after signed fails)", "int overflowing to -1", "long long", "UB", "For hex/octal, if int doesn't fit, unsigned int is tried before long. 0xFFFFFFFF is unsigned int 4294967295, not -1. Decimal literals never go unsigned until long long.", "Hex typing prefers unsigned; decimal prefers signed widening.", "(long long is tried after unsigned int in hex sequence.)", "Defined literal typing, not UB.", "hard"),
Q("'int a = 1, b = a + 1;' a+1 value/category?", "int prvalue 2", "lvalue (needed for =2)", "xvalue", "Compile error", "Arithmetic produces a prvalue int. Assignment targets a (lvalue), not the expression.", "Operators produce values, not named objects.", "xvalues need move/cast.", "Legal statement.", "easy"),
Q("std::string s; auto& r = s; r = \"x\"; What does r alias?", "s itself (auto& deduces string&): assignment mutates s", "A copy (auto decays)", "A const string", "Nothing: dangling", "auto& preserves reference-ness: r is string&, an alias for s. auto (no &) would copy.", "auto& is deduced, not decayed.", "No const added by auto deduction here.", "s lives until scope end.", "easy"),
Q("decltype((x)) vs decltype(x) for int x: difference?", "decltype((x)) is int& (parenthesized name is lvalue); decltype(x) is int", "Identical: int", "decltype((x)) is int&&", "Both are int&", "decltype of a name alone gives its declared type (int); parenthesized (x) is an lvalue expression, giving int&. The extra parens are semantically load-bearing.", "Parens change value category deduction.", "Double parens of a name yield lvalue, not rvalue.", "Unparenthesized name gives plain int.", "medium"),
Q("'1.0f + 1' type?", "float (float operand + int -> float; NOT promoted to double in this binary op)", "double (floats always promote to double)", "int", "UB: mixed float/int", "Usual arithmetic conversions convert int to float when the other operand is float - the result is float. (Float promotion to double happens only in specific contexts like varargs, not binary arithmetic.)", "Binary op with float yields float.", "No int result with a floating operand.", "Defined conversions apply.", "medium"),
    ]

def _hw8(fam, Q):
    return [
Q("'int i = 5; i / 2 * 2 == 4' true?", "true (int division): 5/2=2, 2*2=4; the leftover 1 is lost", "false: (5/2)*2 == 5", "UB: precedence", "true only with doubles", "Left-to-right: (5/2) integer-divides to 2; times 2 is 4. Remainder is discarded - a classic integer-arithmetic gotcha.", "Integer division truncates before multiplication.", "Defined arithmetic, no UB.", "All-int evaluation; no doubles.", "easy"),
Q("'double average(int total, int count) { return total / count; }' with total=5,count=2 returns?", "2.0 - division performed in int before conversion to double return", "2.5", "UB: int/double mix", "Compile error", "The division happens in the operand types (both int) - converting the result to double afterwards cannot recover the fraction. Cast an operand: total / static_cast<double>(count).", "Conversion occurs after division.", "No UB: plain int division.", "Return conversion is legal but lossy.", "easy"),
Q("'unsigned short s = 65535; s + 1 == 65536' (int promotion)?", "true: s promotes to int, 65536 fits, no wrap", "false: wraps to 0", "UB: overflow", "false: s+1 is unsigned short 0", "Integral promotion widens s to int before +. The classic 'my 16-bit counter wrapped' bug often has exactly this unexpected non-wrap.", "Promotion prevents 16-bit wrap in expressions.", "No overflow in int.", "Result type is int, not unsigned short.", "medium"),
Q("'int x = -1; unsigned y = x; y == UINT_MAX'?", "true (modulo conversion defined)", "false: UB", "false: y keeps -1 bits but not comparable", "Compile error", "Signed-to-unsigned conversion is defined modulo 2^N: -1 -> UINT_MAX.", "Defined modulo behavior.", "Same value; comparison is well-defined.", "Legal conversion.", "easy"),
Q("'float f = 3.4028235e38f; f * 2' type/value?", "inf: float overflow to infinity (defined IEEE), result float", "double max", "UB", "Clamps to FLT_MAX", "Floating overflow yields infinity per IEEE 754. The operation is performed in float (1.0f-style literal promotes int 2 to float).", "Overflow -> inf, not clamp.", "Defined IEEE behavior, not UB.", "No clamping exists.", "medium"),
Q("'auto p = &x;' where x is int: p type?", "int* (pointer to int)", "int& ", "const int*", "int", "Address-of deduces a pointer; auto keeps it pointer. auto& would deduce reference.", "auto& adds &; plain auto on &x gives pointer.", "An lvalue reference, not pointer (different spelling &x vs ref).", "Pointer, not value.", "easy"),
    ]

def _hw9(fam, Q):
    return [
Q("'std::int64_t big = 9223372036854775807LL; big + 1'?", "UB: signed overflow at any width", "Wraps to INT64_MIN", "Clamps to INT64_MAX", "Promotes to double", "Signed overflow is UB regardless of width; only unsigned wraps definedly.", "Wrap is unsigned-only.", "No clamping semantics.", "No silent wide promotion in arithmetic.", "medium"),
Q("'int a[] = {1,2,3}; int* p = a; *(p+3)'?", "UB: one-past-the-end dereference", "Reads 0", "Reads garbage but defined", "Compile error", "p+3 is formable (one past end) but points at no element; dereferencing is UB.", "One-past-the-end holds no element value.", "Reading it is UB, not defined garbage.", "Compiles; runtime UB.", "medium"),
Q("'unsigned char c = 255; c++; c == ?'", "0 (wraps modulo 256 on assignment back)", "256 stored (wider hidden)", "UB: char overflow", "255 (postfix does not modify)", "Increment wraps modulo for unsigned char on assignment back to c; the expression c++ yields the old value 255 promoted to int.", "Unsigned char holds 0..255; ++ wraps.", "Defined modulo, not UB.", "Postfix ++ does modify c.", "medium"),
Q("'bool b = false; b++;' compiles?", "No: built-in ++ on bool is ill-formed; use b = !b or b = true", "Yes: b becomes true", "Yes: b becomes 1 (true)", "UB but compiles", "Increment operators are not defined for bool (removed/ill-formed); compilers reject bool++. (Bool arithmetic via promotion, e.g. +b, is fine.)", "bool has no ++ semantics.", "Rejected, not UB-at-runtime.", "bool via ++ never happens.", "medium"),
Q("'int i = 7; int j = -i / 2; j == ?'", "-3 (truncation toward zero: -7/2 truncates)", "-4 (floor division)", "UB: negative division", "3 (sign dropped)", "Integer division truncates toward zero in C++: -7/2 = -3, remainder -1. Floor semantics would give -4.", "Truncation toward zero, not floor.", "Defined behavior.", "Sign is preserved in the quotient.", "easy"),
Q("'int x = 010;' value?", "8 - leading 0 denotes octal", "10 (decimal)", "Compile error in C++", "10 (leading zeros ignored)", "Octal literals start with 0: 010 = 8. (Binary is 0b.) A classic parsing trap.", "Octal interpretation.", "Legal literal.", "Leading zero is the octal marker, not padding.", "easy"),
Q("'std::string::size_type n = s.length(); n - 1 when s is empty == ?'", "Huge value (size_type unsigned wrap): SIZE_MAX", "-1 as signed -1", "UB", "0 (clamped)", "size_type is unsigned; 0-1 wraps to the maximum value. Guard empty strings before n-1 arithmetic.", "Unsigned wrap is defined.", "Defined modulo behavior.", "No clamping exists.", "medium"),
Q("'1u - 2' type/value (32-bit unsigned)?", "unsigned int, 4294967295 (UINT_MAX)", "int -1", "UB: unsigned underflow", "long -1", "Unsigned arithmetic wraps modulo 2^32: 1u-2 = UINT_MAX. Defined, unlike signed underflow.", "Unsigned wrap is defined.", "Not UB for unsigned.", "Result stays unsigned int.", "easy"),
    ]

# >>NEXT<<
QUESTIONS = build("t02", [_hw1, _hw2, _hw3, _fam_result, _hw4, _fam_conv, _fam_cat, _hw5, _fam_stmt, _fam_ub, _hw6, _hw7, _hw8, _hw9])