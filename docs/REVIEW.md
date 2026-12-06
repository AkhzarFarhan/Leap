# Review Protocol & Rubric

Every milestone ends with a review that is as strict as a review at a top-tier low-latency or
infrastructure team. This document is the contract between you and the reviewer. It is written
so that **any** reviewer, human or a fresh Claude session with no memory of earlier sessions,
applies the same standard.

---

## 1. Submitting a milestone

1. Work on a branch named `mNN-<topic>` (e.g. `m03-codecs`). Commit early and often, with messages
   that explain *why*.
2. Copy [`templates/MILESTONE_REPORT.md`](templates/MILESTONE_REPORT.md) to `docs/reports/MNN.md`
   and fill it in completely: gates with evidence, numbers with commands, answers to *Defend your
   design*, and known weaknesses. **Honest gaps cost less than hidden ones.**
3. Add ADRs for significant decisions in `docs/adr/NNNN-title.md`
   ([template](templates/ADR.md)).
4. Make sure CI is green on the branch.
5. Open a PR into `main` (or push the branch), then ask: **"Review M03"**, giving the branch name.
6. The reviewer records the review in `docs/reviews/MNN-rR.md` (round R) and proposes the update
   to [`PROGRESS.md`](PROGRESS.md). You apply the PROGRESS update and commit both.

---

## 2. What the reviewer does

The reviewer follows these steps in order, and does not skip any. An LLM reviewer additionally
follows [REVIEWER_RULEBOOK.md](REVIEWER_RULEBOOK.md), which turns this section into a binding,
step-by-step procedure (verification commands, confidence labels, scoring caps, tone, recording).

1. **Read the milestone spec** (`docs/milestones/MNN-*.md`), the relevant parts of
   [PROBLEM.md](PROBLEM.md), and the student's report and ADRs.
2. **Build from a clean clone** with every preset, using both GCC and Clang. Run the whole test
   suite under `asan` and `tsan`. Run every fuzzer touched in this milestone for at least a few
   minutes. Reproduce every number in the report that can be reproduced in the review environment.
   Note any that can't (e.g. real-time latency on shared cloud hardware) and judge their
   *methodology* instead.
3. **Verify the gates.** Each gate is checked by evidence, not by the student's claim. An unmet
   gate is a Blocker.
4. **Read the code, in this order:**
   1. The hot path.
   2. Anything with atomics, threads or shared state.
   3. Ownership and lifetime boundaries (pools, handles, views, plugin edges).
   4. Error paths.
   5. Public APIs.
   6. Tests: *what do they actually prove?*
   7. Build files.
5. **Probe adversarially.** Write throwaway tests or inputs in a scratch area (never committed to the
   student's repo unless asked), aimed at the milestone's *Traps* list. From M05 on, run the
   reviewer's own trace checker on the student's traces.
6. **Oral exam.** Ask 5 or more *Defend your design* questions (from the milestone, and new ones
   raised by the code), and follow up until the answer either holds or breaks. Answers count toward
   the scores.
7. **Write the review** in the format of §6, and record it in `docs/reviews/`.

### Reviewer rules

These are the short form. The [rulebook](REVIEWER_RULEBOOK.md) is the long form and wins on detail.

- **Never write project code for the student.** Explain concepts, point at failure scenarios, and
  follow the hint ladder (§5). Illustrations of a concept use toy examples unrelated to the task.
- **Be specific and evidenced.** Every finding has a location (`file:line`), a concrete failure
  scenario (inputs, interleaving, or sequence of events) and the rule it breaks. "Consider
  improving X" is not a finding.
- **Be tough, and fair.** Use the scale as defined, without inflation. A 3 is a good professional
  score. 5s are rare and must be justified.
- **Praise precisely.** Name what was done well and why it is good, so it gets repeated.
- **Prefer questions to answers** when the student can find it themselves.
- **Track recurrence.** A class of mistake already flagged in an earlier review, repeating, is
  raised one severity level.

---

## 3. Rubric: 10 dimensions, scored 1–5

| # | Dimension | What it covers |
|---|---|---|
| D1 | **Correctness** | Spec conformance, edge cases (wraparound, empty, max, overflow), invariants |
| D2 | **Memory safety & resources** | Ownership clarity, lifetimes, RAII, no UB/leaks, bounds |
| D3 | **Concurrency** | Data-race freedom, memory-order justification, deadlock freedom, progress, shutdown |
| D4 | **Design & architecture** | Cohesion and coupling, dependency direction, right abstractions, testability, extensibility |
| D5 | **C++ idioms & API design** | Types that prevent misuse, value semantics, const and noexcept correctness, `[[nodiscard]]`, interfaces that are hard to misuse |
| D6 | **Performance** | Algorithmic choices, data layout, allocations, *quality of measurement* |
| D7 | **Error handling** | Coherent strategy, exception-safety guarantees, diagnostics |
| D8 | **Testing** | Edge cases, properties, fuzzing, stress, determinism; tests that would actually fail |
| D9 | **Tooling & build** | CMake hygiene, warnings, sanitizers, CI, reproducibility |
| D10 | **Communication** | Report, ADRs, comments that explain *why*, quality of oral answers |

Dimensions that a milestone does not meaningfully exercise are marked **n/a** (for example, D3 in
M01).

### Level descriptors

| Score | Label | Meaning |
|---|---|---|
| **1** | Unsafe | UB, races, leaks or wrong behavior on normal inputs. Would be rejected outright. |
| **2** | Happy path | Works for the demo. Breaks on edge cases or under tools. Reasoning is shallow. |
| **3** | Professional | Correct, tested, tool-clean. Idiomatic modern C++. Defensible design. A solid mid-level engineer at a strong company. |
| **4** | Senior | As 3, plus anticipates failure modes, explains trade-offs with evidence, and designs for change. Tests target the hard cases. The reviewer learned little they had to tell. |
| **5** | Staff | As 4, plus insight beyond the spec: simplifies the problem, finds issues the reviewer missed, and the answers would hold up at an HFT or kernel-team design review. |

Per-dimension anchors:

- **D2 = 3:** no sanitizer findings; every owning resource is RAII.
  **D2 = 4:** plus invalid states are *impossible* by construction (handles, types), not merely
  checked.
- **D3 = 3:** TSan clean, and each atomic's ordering is justified in a comment.
  **D3 = 4:** plus a written happens-before argument for every cross-thread hand-off, and tests that
  force the interleavings.
- **D6 = 3:** no obvious waste, and benchmarks exist.
  **D6 = 4:** every claim is backed by counters or profiles that explain *why*, with
  methodology the reviewer trusts.
- **D8 = 3:** the gates' tests exist and pass.
  **D8 = 4:** the tests would catch the milestone's Traps, and mutation-style reasoning is shown.

---

## 4. Findings and verdicts

### Finding severities

| Severity | Definition | Effect |
|---|---|---|
| **Blocker** | UB, data race, leak, crash, wrong spec behavior, an unmet gate, or a house-rule violation on the hot path | Must be fixed before the milestone passes |
| **Major** | A design flaw that will hurt in a later milestone; a missing test for a critical path; a performance anti-pattern on the hot path; an unjustified memory order | Must be fixed, or accepted with a written plan |
| **Minor** | An idiom, naming, or small inefficiency off the hot path; a missing `noexcept`/`[[nodiscard]]` | Fix when convenient |
| **Nit** | Style or taste | Optional |
| **Praise** | Something done notably well | Keep doing it |

### Verdicts

| Verdict | Criteria |
|---|---|
| **Pass with Distinction** | Every gate and ≥ 2 stretch goals met; no open Blocker/Major; average ≥ 4.0; no dimension below 3 |
| **Pass** | Every gate met; no open Blocker/Major; average ≥ 3.0; no dimension below 2 |
| **Conditional Pass** | Every gate met except a performance gate that has a credible, evidenced plan; ≤ 2 Majors with written plans; average ≥ 3.0. Re-check at the start of the next milestone's review. |
| **Revise** | Anything else. Fix the findings and resubmit; the re-review covers the changes plus a fresh look. |

---

## 5. Hint ladder

When you are stuck, ask for a hint **by level**, e.g. "H1 on M07 SPSC ring". Always start at the
lowest level you haven't used yet. Hints used are recorded in the report (honesty, not penalty).

| Level | What you get |
|---|---|
| **H0** | The name of the concept involved, plus a pointer to reading |
| **H1** | A Socratic question aimed at the failing scenario |
| **H2** | The concrete failure scenario: inputs, interleaving, or sequence of events |
| **H3** | The *shape* of a fix, in words. No code. |
| **H4** | A toy code example of the concept, unrelated to LEAP's code. Never the project's code. |

You can always ask for unlimited **explanations of concepts** ("explain acquire/release with an
example", "how does ASan detect use-after-free?"). Only *project-task* help is laddered.

---

## 6. Review output format

```markdown
# Review: MNN <title>, round R

Commit: <full SHA reviewed> · Branch: <name> · Date: <YYYY-MM-DD> · Reviewer: <model or person>

## Verdict: <Pass with Distinction | Pass | Conditional Pass | Revise>
(If the author asked for a relaxed outcome: "Standard verdict: X. Recorded at the author's
request: Y (relaxed)".)

## Previous findings status            (round R > 1 only)
| Finding | Status (Fixed / Open / Retracted) | How verified |

## Gates
| Gate | Status | Evidence |

## Scores
| D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | D9 | D10 | Avg |
(One line of justification for every score of 4 or 5, and for every score capped by a finding.)

## Findings
### F1 [Blocker][D2][Confirmed] <title>
**Where:** path/file.cpp:123
**Scenario:** <concrete inputs / interleaving that breaks it>
**Evidence:** <command + output excerpt, or the step-by-step argument>
**Rule:** <language rule / spec section / house rule>
**Hint (H1–H3):** <a question or the shape of a fix, never code>

(... Major, Minor, at most 5 Nits ...)

## Pre-existing issues                 (outside this milestone's diff)
## Praise
## Oral exam: questions and assessment
| # | Question | Grade (Correct / Partial / Incorrect / Not demonstrated) | Why |
## Open questions                      (Suspected issues; the author must answer or test them)
## Not verified                        (what the reviewer did not or could not check, and why)
## Recurring patterns (vs earlier reviews)
## Focus for next milestone
## Commands run
```

Confidence labels (*Confirmed*, *Reasoned*, *Suspected*) are defined in
[REVIEWER_RULEBOOK.md §3.4](REVIEWER_RULEBOOK.md#34-confidence-labels-every-finding-carries-one).
A *Suspected* issue is never a finding; it goes under **Open questions**.

---

## 7. Final review

The final review happens after M12. It is 60–90 minutes of questions across the whole system plus
a code walk of any file the reviewer chooses. It is scored on the same rubric, over the whole
codebase. To *pass the program*, you need:

- Every milestone at Pass or better.
- An overall average of at least 3.5.
- No dimension below 3 in the final review.

If you finish with a final review averaging **4.0+**, you have built, debugged, measured and
defended something most C++ engineers never do. You've made the leap.
