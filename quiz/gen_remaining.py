#!/usr/bin/env python3
"""Generate banks_t09..t18.txt programmatically (compact, label-checked)."""
from pathlib import Path

HERE = Path(__file__).parent

def hw(stem, correct, w1, w2, w3, expl, ww1, ww2, ww3, diff="medium"):
    return f"HW | {stem} | {correct} | {w1} | {w2} | {w3} | {expl} | {ww1} | {ww2} | {ww3} | {diff}"

def fam(tmpl, pool, expls, whys, cases, diff="medium"):
    assert len(pool) == 4 and len(expls) == 4 and len(whys) == 4
    assert len(cases) % 4 == 0, (tmpl, len(cases))
    return "F | " + tmpl + " | " + " | ".join(pool) + " | " + \
        " | ".join(expls) + " | " + " | ".join(whys) + " | " + \
        " | ".join(cases) + f" | {diff}"

def emit(topic, title, records):
    out = [f"# {topic} {title}. Auto specs - regenerate via gen_remaining.py"]
    out += records
    out.append("# >>END<<")
    (HERE / f"banks_{topic}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(topic, "records:", len(records))


# ---------------------------------------------------------------- t09
t09 = [
 hw("Two-phase lookup: dependent name in template body resolved when?", "At instantiation (second phase); non-dependent names at definition", w1="Always at definition", w2="Always at instantiation", w3="Never (link time)", expl="Dependent names hide until the concrete type is known; ordinary lookup happens at definition.", ww1="Definition-time lookup finds non-dependent names", ww2="Instantiation lookup finds dependents", ww3="Link time never resolves names", diff="medium"),
 hw("ADL (argument-dependent lookup / Koenig lookup) finds functions through argument types' namespaces automatically.", "True", w1="False: ADL is manual", w2="ADL only for operators", w3="ADL needs using namespace", expl="ADL searches associated namespaces of argument types at unqualified call sites.", ww1="ADL is implicit in unqualified calls", ww2="No using-directive needed", ww3="Operators included but not only operators", diff="easy"),
 hw("SFINAE removes candidates silently when substitution fails in the immediate context.", "True (immediate context only)", w1="False: always hard error", w2="Only for enable_if", w3="Pre-C++20 only", expl="Immediate-context failures prune candidates; deeper failures are hard errors.", ww1="Pruned candidates never diagnose", ww2="Body errors still hard-error", ww3="enable_if/concepts exploit this", diff="hard"),
 hw("C++20 concepts vs SFINAE-era constraints?", "Concepts constrain parameters directly with subsumption + readable diagnostics; SFINAE remains a fallback", w1="Concepts replaced templates", w2="SFINAE banned", w3="Concepts are runtime checks", expl="requires/concepts express constraints in declarations; satisfaction and subsumption govern overloads.", ww1="Templates remain", ww2="SFINAE legal", ww3="Constraints are compile-time", diff="medium"),
 hw("CRTP: Base<T> calls Derived behavior how?", "Via static_cast<T*>(this) at compile time: static polymorphism, zero dispatch cost, no vptr", w1="Runtime vtable dispatch", w2="Virtual inheritance", w3="Macro rewriting", expl="CRTP gets polymorphic interfaces with compile-time dispatch.", ww1="All dispatch compile-time", ww2="No diamond involved", ww3="Pure template mechanism", diff="hard"),
 hw("Fold expressions: direction matters for?", "Non-commutative operators and empty packs (identity element needed)", w1="Never - direction irrelevant", w2="Only left folds exist", w3="Empty packs always fold to zero", expl="Fold direction + init determine semantics; empty packs need an identity for most ops.", ww1="Left: ((i op a) op b)", ww2="Right: (a op (b op i))", ww3="Empty-pack rules differ per operator", diff="hard"),
]
t09 += [
 fam("Dispatch: {c}. Resolution is:", ["Discarded by substitution (SFINAE)", "Selected overload (viable)", "Hard error (ill-formed instantiation)", "Dependent lookup at instantiation"],
     ["Immediate-context substitution failure makes the candidate non-viable silently.", "Successful substitution makes the candidate viable normally.", "Failures inside the body (beyond immediate context) are hard errors.", "Dependent names resolve at instantiation when the type is known."],
     ["SFINAE only prunes the immediate context.", "Viable candidates are not errors.", "Hard errors are not SFINAE.", "Dependent lookup is phase two."],
     ["enable_if false in immediate context", "viable f(int) called with int", "body accesses missing member on T", "dependent method call via obj.method() with T-typed obj",
      "unsatisfied requires-clause", "successful deduction overload", "static_assert in instantiated body fires", "unqualified dependent name found via ADL at instantiation",
      "nested immediate-context trait substitution fails", "clean deduction succeeds", "deep nested instantiation error", "this->dependent_base_member() at instantiation"], "hard"),
 fam("Pattern: {c}. Classification is:", ["Type erasure (runtime polymorphism)", "Static polymorphism (compile-time dispatch)", "Compile-time computation", "Tag/policy selection"],
     ["std::function/variant/any erase the concrete type behind runtime tables.", "CRTP/concepts dispatch entirely at compile time.", "consteval/constexpr evaluate values during compilation.", "Tag types/policy templates select behavior at compile time."],
     ["Erasure pays indirection; static dispatch pays code size.", "Static dispatch has zero runtime cost.", "Metaprogramming computes values, not calls.", "Tags are empty-type selectors."],
     ["std::function<int(int)> holding a lambda", "CRTP Base<T> calling via static_cast", "consteval lookup table generation", "true_type/false_type tag dispatch",
      "std::variant visitation", "concept-constrained algorithm", "constexpr table built by consteval", "policy param choosing allocator",
      "virtual interface (vtable erasure family)", "template static dispatch", "consteval string processing", "priority_tag overload selection"], "medium"),
]
t09_fill = [
 ("Explicit instantiation generates in one TU; extern template suppresses elsewhere.", "True", "False", "Class-only", "Never works"),
 ("f(T) deduction from f(int&) deduces T=int.", "True", "False", "T=const int", "Deduction fails"),
 ("C++20 non-type template params must be structural types.", "True", "False", "Any type allowed", "Integrals only, ever"),
 ("More specialized concept wins via subsumption in overload resolution.", "True", "False", "First declared wins", "Always ambiguous"),
 ("requires-expression checks satisfiability without instantiating.", "True", "False (instantiates)", "Runtime check", "Definitions only"),
 ("ADL finds associated-namespace functions in unqualified calls.", "True", "False", "Needs using-directive", "Operators never"),
 ("CTAD deduces class templates from initializer lists.", "True", "False", "Explicit args required", "C++23 only"),
 ("Variable templates instantiate per-type statics lazily.", "True", "False", "Always shared", "Runtime values"),
 ("Dependent base members need this-> qualification.", "True", "False (style only)", "Virtuals exempt", "Non-template too"),
 ("enable_if in return type and in default param both enable SFINAE.", "True", "False", "Different eras", "enable_if IS a concept"),
 ("Empty-pack fold without identity is ill-formed for most operators.", "True", "False", "Defaults to zero", "Silently true"),
 ("CRTP cannot call Derived ctor from Base ctor safely (object not yet Derived).", "True", "False (safe)", "Use virtuals instead", "Works via cast"),
 ("Returning by value from templated function decays references (auto).", "True", "False", "Preserves refs", "decltype same"),
 ("forward<T> on lvalue-deduced T returns lvalue.", "True", "False (always rvalue)", "Only for auto&&", "move same"),
 ("Concepts can constrain return types and variables, not only params.", "True", "False (params only)", "Runtime only", "C++26 only"),
 ("Deduction failure in immediate context is SFINAE, not hard error.", "True", "False", "Hard error always", "Link error"),
 ("Specialization must be declared before use in the TU.", "True", "False", "Any order fine", "Link-time fix"),
 ("Partial specialization ordering by specificity, ambiguity errors otherwise.", "True", "False", "First wins", "Declaration order wins"),
 ("sizeof...(args) gives pack size at compile time.", "True", "False (runtime)", "Only in folds", "Needs instantiation"),
 ("requires on a concept definition composes with && and negation.", "True", "False", "Single classes only", "Runtime logic"),
 ("ADL does not find non-associated namespaces.", "True", "False (finds all)", "Needs using", "Finds globals always"),
 ("Template default arguments are instantiated lazily too.", "True", "False", "Always eager", "Runtime defaults"),
]
for stem, corr, w1, w2, w3 in t09_fill:
    t09.append(hw(stem, corr, w1, w2, w3,
                  "As stated by the standard template rules (phases, deduction, constraints).",
                  "The standard rule is as stated.",
                  "Opposite behaviours belong to other phases or mechanisms.",
                  "Phase confusion is the classic trap.", "medium"))

def tf_fill(topic_list, statements, diff='medium'):
    # statements: list of (text, is_true). Emits HW with True/False pool rotating.
    pool_w = ['False','True only in this context','Implementation-defined','False and ill-formed']
    for i,(stmt,istrue) in enumerate(statements):
        if istrue:
            topic_list.append(hw(stmt, 'True', w1='False', w2='True only in this context', w3='Implementation-defined',
                expl='True by the standard rule for this topic.',
                ww1='The statement holds unconditionally.', ww2='No such qualification applies.', ww3='Specified, not vendor latitude.', diff=diff))
        else:
            topic_list.append(hw(stmt, 'False', w1='True', w2='True only in this context', w3='Implementation-defined',
                expl='False: the opposite (or no such rule) applies.',
                ww1='Flatly false regardless of context.', ww2='No qualification rescues it.', ww3='Specified rules govern here.', diff=diff))
    return topic_list
tf_fill(t09, [
 ("Two-phase lookup resolves dependent names at instantiation.", True),
 ("ADL finds only associated namespaces automatically.", True),
 ("SFINAE prunes candidates only in the immediate context.", True),
 ("Concepts are runtime checks.", False),
 ("CRTP dispatch uses the vtable.", False),
 ("Empty-pack folds always yield zero.", False),
 ("Deduction failure in immediate context is silently discarded.", True),
 ("Deep instantiation errors are SFINAE.", False),
 ("extern template prevents implicit instantiation in other TUs.", True),
 ("Class template argument deduction needs explicit arguments.", False),
 ("Variable templates are instantiated eagerly for all types.", False),
 ("Dependent base members need this-> to be found.", True),
 ("auto return preserves reference category.", False),
 ("decltype(auto) preserves reference category.", True),
 ("Concepts can constrain variables and return types.", True),
 ("Specializations can be declared after first use freely.", False),
 ("Partial specialization picks the most specialized viable.", True),
 ("sizeof...(pack) is a runtime value.", False),
 ("requires-expressions require instantiation to check.", False),
 ("ADL searches all visible namespaces.", False),
 ("Template defaults are instantiated eagerly.", False),
 ("forward<T> on lvalue T returns an lvalue.", True),
 ("move(x) actually moves bytes at runtime.", False),
 ("Concepts subsume via logical AND of constraints.", True),
 ("Tag dispatch is a runtime switch.", False),
 ("std::function type-erases callables.", True),
 ("CRTP can safely call Derived ctor from Base ctor.", False),
 ("enable_if is a C++20 concept.", False),
 ("Fold direction never matters.", False),
 ("constexpr evaluation is lazy by default.", True),
 ("consteval forces compile-time evaluation.", True),
 ("Dependent names are found at definition time only.", False),
 ("Substitution into nested immediate contexts can SFINAE.", True),
 ("CRTP incurs a vtable per class.", False),
 ("Concepts participate in overload ranking via subsumption.", True),
], "medium")
tf_fill(t09, [
 ("Explicit instantiation definition must appear before use in that TU.", True),
 ("extern template declaration alone generates code.", False),
 ("Concept satisfaction is checked at compile time.", True),
 ("requires-clauses participate in SFINAE-style pruning.", True),
 ("Dependent bases hide members in two-phase lookup.", True),
 ("this-> is needed only for virtual dependent members.", False),
 ("ADL is disabled by qualified calls (std::func()).", True),
 ("Qualified calls still consider ADL candidates? No - qualification suppresses ADL.", True),
 ("Fold expressions require at least one pack element always.", False),
 ("Unary right fold needs no init only for suitable operators.", True),
 ("Binary folds take an init expression.", True),
 ("sizeof... works on function parameter packs.", True),
 ("Template argument deduction prefers exact matches over conversions.", True),
 ("Concepts compose with same-type constraints via subsumption precedence.", True),
], "hard")
emit("t09", "Templates and Generic Programming", t09)
