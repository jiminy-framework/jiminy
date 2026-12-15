# ASPIC+ Research Opportunities in JIMINY

> This document separates established results from engineering contributions,
> hypotheses and open theoretical problems. It does **not** claim scientific
> novelty: no systematic literature review has been performed, and any potential
> contribution must be validated against the existing literature before being
> presented as new.

## 1. Established results (standard ASPIC+ and Dung)

These are established results from the literature, implemented and used here:

- ASPIC+ argument construction from a knowledge base split into axioms and
  ordinary premises, with strict and named defeasible rules
  (Modgil & Prakken 2014).
- Undermining, rebutting and undercutting attacks, including the restricted and
  unrestricted rebut variants (Modgil & Prakken 2014; Caminada & Amgoud 2007).
- Preference-dependent and preference-independent attacks; undercuts and
  contrary attacks are preference-independent (Modgil & Prakken 2013/2014).
- Last-link and weakest-link argument orderings with elitist and democratic set
  comparisons (Modgil & Prakken 2013, Definitions 19–21).
- Dung semantics: conflict-free, admissible, complete, grounded, preferred,
  stable, naive (Dung 1995).
- Rationality postulates: subargument closure, strict-rule closure, direct and
  indirect consistency, under transposition closure and consistency assumptions
  (Caminada & Amgoud 2007; Modgil & Prakken 2014).
- Classical negation as contradictories; asymmetric contrariness.

The implementation is validated by differential tests against an independent
reference evaluator for all directed graphs on up to three arguments, plus
random larger frameworks and literature examples.

## 2. Engineering contributions

These are engineering contributions of this repository, not scientific claims:

- A finite, ground-literal ASPIC+ implementation with deterministic argument
  identifiers and canonical deduplication.
- Explicit completeness indicators for argument construction and semantics
  (`ArgumentConstructionResult`, `SemanticsLimit`, `BackendLimit`); truncated
  results are never presented as complete.
- An independent explanation verifier that re-checks premises, rules,
  arguments, attacks, defeats, preference decisions, extensions and acceptance,
  with machine-readable results and negative tests.
- Configurable transposition closure with provenance for generated strict rules.
- Pluggable semantics backends: exhaustive reference, native backtracking, and
  optional external SAT (when installed), differentially tested.
- A JIMINY→ASPIC+ adapter with explicit policies and conversion diagnostics.
- A CLI, JSON/YAML/DOT serialization, reproducible benchmarks, and packaging
  metadata.

## 3. Potential scientific contributions (hypotheses)

The following are **hypotheses**, not established results:

### 3.1 Stakeholder-aware preference construction

JIMINY's stakeholder authority is not a rule ordering in the ASPIC+ sense. A
research question is whether a family of authority-derived argument orderings
can be characterised that yields a unique preferred extension matching the
greedy JIMINY outcome under stated conditions. This would require a formal
comparison of greedy normative procedures and Dung semantics.

### 3.2 Normative reasoning with multiple stakeholders

ASPIC+ preferences are usually given. JIMINY derives them from stakeholders and
context. A potential contribution is a formal account of *stakeholder-dependent*
preference generation and its interaction with rationality postulates. The
literature on value-based argumentation and multi-agent argumentation is
relevant and must be reviewed before claiming novelty.

### 3.3 Independently verifiable explanations

The explanation verifier is an engineering contribution. A scientific question
is what guarantees a verifier can provide (soundness, completeness, complexity)
for structured argumentation explanations, and how verification interacts with
defeasible reasoning and preferences. This connects to work on explanation in
argumentation and to proof-carrying explanations.

### 3.4 Counterfactual and causal explanations

JIMINY currently has narrative/causal traces, not formal causal reasoning.
Integrating structural causal models with ASPIC+ would raise questions about
the relationship between argumentative counterfactuals (what if a premise were
removed?) and structural counterfactuals (what if an intervention were
performed?). This is a research direction, not an established result.

### 3.5 Accountability in autonomous systems

Causal responsibility (Chockler–Halpern, Halpern–Pearl) is distinct from moral,
legal or institutional responsibility. A potential contribution is a formal
account that connects causal responsibility, norm compliance and argumentative
justification for autonomous decisions. This requires a careful literature
review and explicit assumptions.

## 4. Open theoretical problems

- **Greedy vs Dung**: characterise when a greedy authority procedure corresponds
  to skeptical acceptance in a Dung semantics.
- **Permissions**: find a faithful ASPIC+ encoding of permissive norms and
  obligation filtering, if one exists.
- **Dynamic authority**: represent context-dependent stakeholder authority
  without freezing it into static preferences.
- **Cyclic theories**: determine which finite quotient or bounded-unrolling
  abstractions preserve ASPIC+ semantics; current quotient mode is experimental.
- **Transposition closure**: characterise the complexity and semantic effect of
  automatic transposition closure for large rule sets.
- **Explanation verification**: establish soundness/completeness guarantees for
  independent explanation verifiers.
- **Causal–argumentative integration**: relate structural causal counterfactuals
  to argumentative counterfactuals and to norm violation.

## 5. Research opportunities in JIMINY

- Normative reasoning for autonomous systems with multiple stakeholders.
- Stakeholder-aware preferences and their formal properties.
- Explainability and independently verifiable explanations.
- Counterfactual reasoning and causal accountability.
- Integration of normative reasoning, structured argumentation and causal
  models.
- Scalable semantics for structured argumentation with preferences.

## 6. Caveats

- No claim of novelty is made without a literature review.
- Empirical tests are not mathematical proofs.
- The JIMINY adapter is a pragmatic mapping; no equivalence theorem is claimed.
- Experimental features (quotient cycles, strict regulative norms, SAT backend)
  are labelled as such and must not be presented as standard ASPIC+.
