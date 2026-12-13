# Argumentative vs Structural Counterfactuals

> Design note for roadmap item C32. It distinguishes two counterfactual
> notions that this repository implements separately, states the conditions
> under which they could be composed, and explains why no composition API is
> implemented. Claims marked **hypothesis** are not established results.

## 1. Purpose

Two different questions are often phrased as "what if …":

1. **Structural (causal) counterfactual.** In a structural causal model,
   given what was observed, what would the outcome have been if `X` had been
   set to `x'` by an intervention? This is Pearl's abduction–action–prediction
   recipe and is implemented by `CausalModel.counterfactual`
   (`jiminy/causal/model.py`).
2. **Argumentative counterfactual.** In an argumentation theory, if a premise
   or rule were removed, would a conclusion still be accepted under a chosen
   semantics? This is a robustness/sensitivity question and is implemented by
   `jiminy.aspic.explanations.sensitivity_analysis`.

They are not the same operation, and this note keeps them distinct.

## 2. Formal definitions

### 2.1 Structural counterfactual (`do`-counterfactual)

A finite deterministic SCM is `M = (V, E, U, f)`. Fix a context `u` and
observations consistent with it. The counterfactual query "if `X` had been
`x'`, would `Y = y`?" is answered by:

1. **Abduction**: enumerate the exogenous assignments `u'` consistent with the
   observations (`CausalModel.abduct`).
2. **Action**: replace the equations of `X` by the constants `x'` (the
   do-operator).
3. **Prediction**: evaluate `Y` in each resulting world
   (`CausalModel.evaluate(interventions=...)`).

If several exogenous assignments are consistent, several outcomes are reported
and `unique` records whether they agree. No probability is invented. The result
is relative to the model and the observations.

### 2.2 Argumentative counterfactual (premise/rule removal)

An ASPIC+ theory `T = (KB, R, …)` induces arguments, attacks, defeats and, under
a semantics `σ`, a set of extensions. `sensitivity_analysis(T, φ, σ, …)` removes
one premise or one rule at a time and reports whether the skeptical/credulous
acceptance of `φ` changes. The result is relative to `T`, `σ`, the ordering and
the comparison used.

## 3. Differences

| Aspect | Structural counterfactual | Argumentative counterfactual |
|---|---|---|
| Object changed | Structural equations (mechanisms) | Knowledge base / rules (support) |
| Core operation | `do(X = x')` | `T \ {p}` or `T \ {r}` |
| Semantics | Deterministic functions + abduction | Dung/ASPIC+ extensions under `σ` |
| Non-monotonicity | Multiple worlds under abduction | Acceptance is non-monotonic in premises/rules |
| What it answers | "What would the outcome be?" | "Would the conclusion still be accepted?" |
| Evidence used | Exogenous context and observations | Premises, rules, preferences |
| Failure mode | `CausalLimit` on exhaustive search | Explicit no-extension representation |

A `do`-counterfactual changes a **mechanism**; a premise-removal counterfactual
changes the **set of premises or rules**. Neither operation is definable from
the other in general.

## 4. When composition could be justified

The bridge (`jiminy.causal.aspic_bridge`) already encodes causal *claims* as
defeasible ASPIC+ conclusions, with each hypothetical context (for example
`@do_L=0`) as a distinct literal. This makes the following **hypotheses**
expressible, but not proved:

- **H1 (workflow composition).** A structural counterfactual can be *fed into*
  argumentation: compute the SCM counterfactual, encode its result as a claim,
  then ask whether that claim survives premise/rule removal in the resulting
  theory. This is a two-step workflow, not a new semantics.
- **H2 (restricted correspondence).** Premise removal within an
  intervention-context literal models "what if the evidence for this claim were
  absent", not "what if `X` had been `x'`". The two coincide only if each
  intervention is encoded as its own context with its own evidence axiom.
- **H3 (soundness conditions).** Any composition is conjectured sound only for
  ground propositional ASPIC+, a single extension (or skeptical acceptance),
  finite deterministic acyclic SCMs, and a bridge encoding that is faithful to
  the causal claims. This is a conjecture, not a theorem.
- **H4 (non-reducibility).** A do-counterfactual is not reducible to
  premise-removal counterfactuals: premise removal cannot create a world in
  which a variable is forced contrary to its structural equation unless the
  encoding explicitly carries intervention-context evidence.

## 5. Decision: no composition API

A formal composition API is **not** implemented, for these reasons:

1. It would require a correspondence theorem between structural mechanisms and
   ASPIC+ rules; none is established (see the JIMINY–ASPIC+ relationship
   document and roadmap item A23).
2. A naive API would conflate "remove the evidence for a claim" with "intervene
   on a mechanism", which is exactly the distinction the integration is built
   to preserve.
3. Shipping such an API would imply an equivalence the repository cannot
   justify. The honest position is a documented comparison plus the workflow in
   H1, with composition left as open research.

If a restricted API is later justified, it should be an explicit two-step
operation: (1) compute the structural counterfactual with the SCM, then
(2) encode its result as a causal claim and run argumentative sensitivity on the
resulting theory. That preserves both paradigms and makes the two steps
inspectable.

## 5.1 Separated counterfactual query interface (C32)

`jiminy/causal/coordination.py` implements one query per changed object.  It does
**not** compose them:

| Kind | Object changed | Engine |
|---|---|---|
| `argumentative_premise_removal` | a premise in the knowledge base | ASPIC+ |
| `argumentative_rule_modification` | a rule (removed or replaced) | ASPIC+ |
| `normative_policy_modification` | norms, context or authority | JIMINY |
| `preference_modification` | rule preference relation | ASPIC+ |
| `structural_intervention` | structural equation via `do` | causal |
| `structural_mechanism_modification` | a structural equation (perturbation) | causal |
| `exogenous_context_modification` | the exogenous assignment | causal |

Each result records `kind`, `engine`, `question`, `before`, `after`, `changed`,
`assumptions`, and the explicit flags `composition_claimed=False` and
`equivalence_claimed=False`.  `run_counterfactual_query(kind, **kwargs)`
dispatches by kind.

### Examples and counterexamples

- **Redundant intervention.** In `F = L ∨ M` with `L=1, M=1`, the structural
  query `do(L=0)` leaves `F=1`.  Removing the premise `L=1` from an
  argumentation theory may change whether the claim `L=1` is accepted, but it
  does not change the structural outcome.  The two answers can agree
  numerically while answering different questions.
- **Non-reducibility (H4).** A `do`-counterfactual is not reducible to premise
  removal: premise removal cannot create a world in which a variable is forced
  contrary to its structural equation unless the encoding explicitly carries
  intervention-context evidence.
- **Mechanism vs rule.** `replace_equation(F, 0)` changes the physical
  mechanism and gives `F=0`; removing a defeasible rule that supports a claim
  about `F` changes only the argumentative support.  Neither operation models
  the other.
- **Normative policy vs structure.** Adding or removing a norm changes JIMINY's
  obligations; it does not change any causal mechanism, and a structural
  intervention does not change any norm.

The interface is deliberately *coordinated but separated*: callers can run each
query independently and compare the results, but no composed semantics is
asserted.

## 6. Worked example: forest fire

Model: `F = L or M`, actual context `L = 1, M = 1`, so `F = 1`.

- **Structural counterfactual.** `do(L = 0)` gives `F = 1` (the match still
  lights the fire). With the observation `F = 1` and `M = 1` abducted, the
  counterfactual `do(L = 0)` also gives `F = 1`. The causal answer is "the fire
  would still have happened".
- **Argumentative counterfactual.** Encode `F = 1` as a claim and remove the
  premise supporting `L = 1`. The cause claim about `L` may lose support and
  the acceptance status of `L`'s cause argument can change. That answers a
  different question: whether the argument survives without that premise, not
  what would physically happen if `L` were 0.

The two answers can agree numerically while answering different questions; the
agreement is not evidence of equivalence.

## 7. Open problems

- A precise correspondence between structural mechanisms and ASPIC+ rules
  (related to roadmap item A23).
- Soundness/completeness of composing causal and argumentative sensitivity
  under multiple extensions and partial preferences.
- A semantics for intervention-context literals that is provably faithful to
  the do-operator.
- Empirical evaluation of whether the two-step workflow in H1 is useful in
  practice.

No composition API is claimed, and no equivalence between the paradigms is
asserted.
