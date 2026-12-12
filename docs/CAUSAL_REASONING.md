# Causal Reasoning in JIMINY

> Optional subsystem. It is independent of the normative engine and of the
> ASPIC+ subsystem. It implements finite deterministic acyclic structural causal
> models (SCMs). Probabilistic, temporal and cyclic models are not implemented.
> Causal inference is kept separate from logical inference, normative rules,
> argumentative support and statistical association.

## 1. Formal foundations

Primary references:

- Pearl, J. (2009). *Causality: Models, Reasoning, and Inference* (2nd ed.).
  Cambridge University Press.
- Halpern, J. Y., & Pearl, J. (2005). *Causes and explanations: A structural-model
  approach. Part I: Causes.* British Journal for the Philosophy of Science 56(4),
  843–887.
- Halpern, J. Y. (2016). *Actual Causality.* MIT Press.
- Chockler, H., & Halpern, J. Y. (2004). *Responsibility and blame: A
  structural-model approach.* Journal of Artificial Intelligence Research 22,
  93–115.

### 1.1 Structural causal model

A finite deterministic SCM is a tuple `M = (V, E, U, f)` where:

- `V` is a finite set of variables, each with a finite domain;
- `U ⊆ V` is the set of exogenous variables (roots whose values are supplied by
  a world/unit);
- `E` is a set of structural equations, one per endogenous variable
  `V \ U`, each of the form `X = f_X(Pa(X))`, where `Pa(X) ⊆ V` are the parents;
- the parent relation is acyclic (a DAG).

The causal graph is defined by the declared parents. A structural equation must
only reference its declared parents; expressions that reference an undeclared
variable are rejected at construction. This keeps the graph and the equations
consistent. Python-function equations are accepted but their dependency set
cannot be checked statically; the caller is responsible for using only the
declared parents.

### 1.2 Evaluation

Given an exogenous assignment `u` (a complete assignment to `U`), evaluation
computes every endogenous variable in topological order. The result is the
unique world `M(u)`.

### 1.3 Interventions (do-operator)

An intervention `do(X = x)` replaces the structural equations of the variables
in `X` by constants. Downstream variables are recomputed; upstream variables are
unchanged. This is Pearl's `do`-operator.

### 1.4 Counterfactuals

A counterfactual query has three steps (Pearl's abduction–action–prediction):

1. **Abduction**: find exogenous assignments consistent with the observations.
2. **Action**: apply the intervention.
3. **Prediction**: evaluate the resulting worlds.

Because the model is finite, abduction is exact: the implementation enumerates
the finite exogenous assignments and keeps those consistent with the
observations. If several assignments are consistent, all predicted outcomes are
reported; no probability is invented. The result includes `unique` and the
list of abducted assignments.

### 1.5 Actual causation (Halpern–Pearl)

For an actual world `(M, u)` and an event `X = x`, `X = x` is an actual cause of
a Boolean outcome `φ` if:

- **AC1**: `X = x` and `φ` are true in `(M, u)`.
- **AC2**: there is a partition `(Z, W)` of the variables with `X ⊆ Z` and a
  setting `(x', w')` such that:
  - (a) `[X←x', W←w']` makes `φ` false;
  - (b) for every subset `Z'` of `Z`, `[X←x, W←w', Z'←z*]` makes `φ` true,
    where `z*` is the actual value of `Z'`.
- **AC3**: `X` is minimal (no proper subset satisfies AC1–AC2).

The implementation performs an exhaustive search over subsets and finite
domains. For every cause set it selects the witness with the **fewest changes**
relative to the actual context; this witness is needed for the responsibility
formula. It excludes the trivial self-cause `outcome = outcome` by default
(`exclude_outcome=True`); set it to False to follow the paper's remark that
self-causation is allowed.

The original Halpern–Pearl (2005) definition is the default. The updated
definition from Halpern (2016), *Actual Causality*, is available via
`actual_causes(..., variant="updated")`. Its AC2(bu) adds the requirement that
sufficiency still holds when any subset `W'` of the witness set `W` is restored
to its actual value, in addition to the original subsets `Z'` of `Z`. In the
book's Example 2.8.1 (`D = (A ∧ B) ∨ C` with `A=1, B=0, C=1`), the original
definition makes `A` a cause while the updated definition does not.

An optional normality ordering can be supplied via `at_least_as_normal`, a
partial preorder on worlds `f(witness_world, actual_world) -> bool`. It
implements AC2+(a) of Halpern & Hitchcock (2015) (also Halpern 2016, §3.2): a
witness world must be at least as normal as the actual world. This removes, for
example, the "bogus prevention" cause (Halpern 2016, Example 3.4.1), where the
actual world and the only witness are incomparable. The default (`None`) leaves
the cause set unchanged.

### 1.6 Causal responsibility (Chockler–Halpern)

For a cause set `X = x`, the degree of responsibility is

```
dr(X = x) = 1 / (k + 1)
```

where `k` is the minimal number of variables in the witness set `W` whose value
differs from the actual context — equivalently, the minimal number of changes
needed to make `X = x` critical. This is the Chockler–Halpern definition. It is
**not** `1/|X|`.

Consequences:

- In the forest-fire overdetermination example (`F = L or M`, `L = M = 1`), each
  cause has responsibility `1/2`: one change (extinguishing the other fire) is
  needed to make it critical.
- In the conjunctive example (`F = L and M`), each cause has responsibility `1`.
- In the Suzy–Billy preemption example, Suzy has responsibility `1` and Billy
  has responsibility `0`.

The per-variable responsibility used by reports is a documented **extension**:
the responsibility of a variable is the maximum responsibility over the minimal
cause sets that contain it. It returns `0` when the variable is in no minimal
cause. This is structural responsibility, not moral, legal or institutional
responsibility.

### 1.7 Blame (Chockler–Halpern)

Blame is the expected responsibility relative to an explicit epistemic state.
The implementation accepts a finite probability distribution over exogenous
assignments (the prior), validates that probabilities are non-negative and sum
to one, and computes

```
blame(v) = Σ_u P(u) · dr(v in world M(u))
```

where the responsibility is `0` in worlds where the outcome does not hold. No
probability is invented. The firing-squad example is reproduced: if exactly one
of `n` marksmen has live bullets and the identity is uniformly unknown, each
marksman has responsibility `1` in one world and `0` in the others, hence blame
`1/n`. This is causal blame relative to the supplied epistemic state, not moral,
legal or institutional blame.

## 2. Implementation

```
jiminy/causal/
├── model.py        Variable, StructuralEquation, CausalModel, expressions,
│                   evaluation, do, abduction, counterfactuals, serialization
├── causes.py       Halpern–Pearl actual causes, minimal explanations,
│                   Chockler–Halpern responsibility and blame,
│                   intervention sensitivity, verifiable explanations
├── sensitivity.py  formal model/graph perturbation sensitivity
├── probabilistic.py finite probabilistic SCMs (explicit prior, exact enumeration)
├── temporal.py     cyclic SCMs and fixed-point / bounded-iteration semantics
├── aspic_bridge.py causal claims → ASPIC+ theories; theory merge
├── normative.py    action evaluation, norm status, provenance, audit trail,
│                   accountability report
├── verification.py independent model/query/explanation verification
└── __init__.py
```

### 2.1 Expressions

Structural equations may use a Python callable or a restricted expression
language. The expression evaluator supports constants, variable names,
arithmetic, comparisons, boolean operators and conditional expressions. It does
not allow function calls, attribute access or subscripts, so it cannot execute
arbitrary code. Python `and`/`or` semantics are preserved (first falsy/truthy
value). `expression_names` extracts the referenced variables for validation, and
`validate_expression` statically rejects unsupported constructs (calls,
attribute access, subscripts, comprehensions, etc.).

### 2.2 Validation

`CausalModel.validate()` checks:

- unique variable names and equation targets;
- exogenous variables have no equation; endogenous variables have exactly one;
- parents are known variables and form a DAG;
- expression equations contain only supported constructs and reference only
  declared parents and known variables;
- evaluated values lie in their declared domains.

Invalid models raise `CausalModelError` at construction.

### 2.3 Limits

Exhaustive causal queries are exponential. `CausalLimit` is raised when the
number of exogenous assignments or counterfactual worlds exceeds an explicit
limit. No partial result is returned as complete.

### 2.4 Verification

`jiminy.causal.verification` recomputes results instead of trusting them:

- `verify_model`
- `verify_intervention`
- `verify_counterfactual`
- `verify_actual_causes`
- `verify_responsibility`
- `verify_blame`
- `verify_causal_explanation`

`verify_causal_explanation` checks the model hash, graph, actual world, outcome,
interventions, counterfactuals, causes, witness-change counts, cause
responsibility, per-variable responsibility and blame. Negative tests mutate
explanations and assert detection.

### 2.5 Model/graph perturbation sensitivity

`jiminy.causal.sensitivity` answers a different question from
`intervention_sensitivity`: how the outcome and its actual causes change when
the **structural equations** change, not when a variable is intervened on.

- `remove_edge(model, parent, child, exogenous)` returns a new model in which
  the `parent -> child` edge is gone. The child's equation is replaced by one
  that evaluates the original equation while holding `parent` at its actual
  value in `exogenous`; the child's dependence on its other parents is kept.
- `replace_equation(model, variable, value)` returns a new model in which the
  equation of `variable` is the constant `value`, removing all its incoming
  edges.
- `sensitivity_analysis(...)` compares the baseline cause search with each
  perturbed model and reports `outcome`, `outcome_changed`, `causes`,
  `removed_causes` and `added_causes`. When no perturbation list is supplied it
  enumerates every edge removal and every constant replacement to a different
  domain value.

The input model is never modified; perturbed models are rebuilt from scratch.
Explicit limits (`max_worlds`, `max_perturbations`) raise `CausalLimit` instead
of returning a partial result. Perturbed models may use Python-function
equations internally and need not be serializable. This is structural
sensitivity, not a probabilistic counterfactual analysis.

### 2.6 Probabilistic SCMs (finite)

`jiminy.causal.probabilistic.ProbabilisticModel` pairs a finite deterministic
`CausalModel` with an explicit prior over its exogenous assignments. The prior
must assign exactly the exogenous variables, have non-negative probabilities and
sum to 1; each assignment is evaluated during validation. Queries are answered
by exact enumeration:

- `probability_of_outcome(outcome, value)` — marginal probability;
- `interventional_probability(interventions, outcome, value)` — under `do(...)`;
- `counterfactual_probability(observations, interventions, query)` — conditions
  the prior on the observations, applies the intervention and returns the
  probability distribution over `query` (with `conditional_prior` and
  `consistent_worlds`); zero-probability observations raise `CausalModelError`;
- `probability_distribution(outcome)` — the marginal distribution.

No probability is invented: the prior is required and validated. Enumeration is
guarded by `max_worlds`, which raises `CausalLimit` instead of returning a
partial result. This is a finite discrete extension; continuous variables,
sampling, parameter learning and probabilistic causal strength are out of scope.

### 2.7 Cyclic and temporal SCMs

`jiminy.causal.temporal.CyclicModel` reuses `Variable` and
`StructuralEquation` but allows cyclic equation graphs. It validates known
parents, one equation per endogenous variable and expression safety, and
exposes `cycles()`. `evaluate(exogenous, policy=...)` implements explicit,
non-truncating policies:

- `"reject"` — raise `CyclicModelError` if a cycle exists; otherwise evaluate
  topologically (identical to the acyclic model).
- `"fixed_point"` — enumerate all fixed points by exact search over the finite
  endogenous domains; no fixed point raises `CyclicModelError`.
- `"unique"` — require exactly one fixed point; more than one raises
  `AmbiguousFixedPointError`, none raises `CyclicModelError`.
- `"least_fixed_point"` — synchronously iterate from `min(domain)`; return the
  stable fixed point, or raise `TemporalLimit` if it does not stabilise within
  `max_iterations`.

Enumeration is guarded by `max_assignments`, which raises `TemporalLimit`
instead of returning a partial result. The least-fixed-point reading assumes
monotone equations over ordered domains; non-monotone equations may oscillate
and then raise. Time-indexed (temporal) variables, delay equations and
continuous dynamics are out of scope; this module provides fixed-point
semantics and bounded iteration only.

### 2.8 Structure learning (limited)

`jiminy.causal.learning.learn_model(observations, variables, order, ...)`
learns a finite deterministic `CausalModel` from a table of complete
observations. It is deliberately limited and does not claim causality from
correlation:

- Assumptions: finite discrete variables; deterministic equations; a supplied
  topological `order` (parents before children) justified by domain knowledge or
  interventions; complete rows; and data covering every parent combination.
- For each endogenous variable it selects the smallest set of earlier variables
  that determines the child and builds an exact lookup table. The result is
  validated with `CausalModel.validate` and reproduces every observation.
- Identifiability limits: the returned model is *a* minimal deterministic
  representation, not necessarily the true graph. Redundant deterministic
  dependencies (e.g. a descendant that is also a function of an ancestor) can
  be represented by a different minimal parent set. Observational data alone
  cannot orient edges; without a justified order the result is only a compact
  description of the data.
- Inconsistent inputs, non-deterministic data, missing parent combinations and
  an insufficient `max_parents` raise `LearningError` rather than imputing.
  Incomplete data is never silently filled in.

### 2.9 First-order/relational layer (limited)

`jiminy.causal.relational.FirstOrderCausalModel` is an isolated, optional layer
over the propositional core. It defines finite object domains
(`ObjectDomain`), fluent schemas parameterised by typed object variables
(`RelationalVariable`), fluent terms (`RelationalTerm`) and equation templates
(`RelationalEquation`). `ground()` instantiates every template over all object
assignments and returns a finite `CausalModel` that is validated with
`CausalModel.validate`.

- Supported fragment: finite object and fluent domains; quantifier-free
  expressions over fluent terms and bound parameters, using the same restricted
  expression language as the core; exhaustive grounding with explicit
  `max_variables`/`max_equations` limits that raise `FirstOrderCausalLimit`
  instead of returning a partial model.
- Equations must be non-overlapping: the target parameters must cover every
  varying parameter, otherwise grounding raises `FirstOrderCausalError`.
- Limitations: no general first-order inference, unification, recursion,
  quantifiers, function symbols or open domains; object domains must be finite
  and known in advance. The layer does not learn relational structure from data
  and does not change the propositional core.

## 3. Usage

```python
from jiminy.causal import (
    CausalModel, StructuralEquation, Variable,
    actual_causes, causal_explanation, blame, responsibility_report,
)

model = CausalModel(
    [
        Variable("L", (0, 1), exogenous=True),
        Variable("M", (0, 1), exogenous=True),
        Variable("F", (0, 1)),
    ],
    [StructuralEquation("F", ("L", "M"), expression="L or M")],
)

world = model.evaluate(exogenous={"L": 1, "M": 1})       # F = 1
assert model.do({"L": 0}, exogenous={"L": 1, "M": 1})["F"] == 1
assert model.do({"L": 0, "M": 0}, exogenous={"L": 1, "M": 1})["F"] == 0

causes = actual_causes(model, {"L": 1, "M": 1}, "F", 1)
print([c.variables for c in causes.causes])              # [('L',), ('M',)]
print([c.responsibility for c in causes.causes])         # [0.5, 0.5]

report = responsibility_report(model, {"L": 1, "M": 1}, "F", 1)
print(report["responsibility"]["L"])                     # 0.5

explanation = causal_explanation(model, {"L": 1, "M": 1}, "F", 1)
# explanation is self-contained and verifiable
```

Blame requires an explicit prior:

```python
prior = [({"L": 0, "M": 0}, 0.5), ({"L": 1, "M": 1}, 0.5)]
print(blame(model, prior, "F", 1, "L")["blame"])
```

## 4. Validation

Tests:

- `tests/test_causal_model.py` — evaluation, interventions, expressions,
  validation, parent consistency, domain violations, counterfactual abduction,
  limits, serialization and DOT.
- `tests/test_causal_causes.py` — forest-fire overdetermination (responsibility
  `1/2`), conjunctive fire (responsibility `1`), preemption (Suzy is a cause,
  Billy is not), irrelevant variables, minimal explanations, blame and prior
  validation.
- `tests/test_causal_reference.py` — differential agreement with an independent
  reference implementation of Halpern–Pearl causation and Chockler–Halpern
  responsibility on random small models and literature examples.
- `tests/test_causal_integration.py` — causal claims to ASPIC+, merging with
  JIMINY theories, action evaluation, audit-trail hash chain and tamper
  detection, accountability report, preference remapping on merge.
- `tests/test_causal_verification.py` — valid and manipulated explanations,
  standalone verification procedures, model verification, negative tests.
- `tests/test_causal_cli.py` — CLI smoke tests including `explain` and
  `sensitivity`.
- `tests/test_causal_learning.py` — limited structure learning on synthetic
  disjunctive-fire and chain data, plus non-deterministic/incomplete data and
  explicit limit errors.
- `tests/test_causal_relational.py` — relational grounding (parameterised
  forest fire and a two-parameter relation), actual causation on the grounded
  model, and explicit schema/grounding errors and limits.

Actual results are recorded in `CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`.

## 5. Assumptions and limitations

- Finite, deterministic, acyclic models only.
- Boolean and finite discrete variables; no continuous variables.
- Exhaustive search; exponential in the number of variables and domain sizes.
- Abduction is exact only for finite exogenous domains.
- Counterfactual results can be non-unique; no probabilities are inferred
  except through an explicit prior for blame.
- Actual causation supports the original (default) and updated Halpern–Pearl
  definitions via `variant`, and an optional normality ordering via
  `at_least_as_normal` (AC2+(a)); the modified HP definition, graded causality,
  sufficient causation and causal strength are not implemented.
- Responsibility follows Chockler–Halpern `1/(k+1)`; the per-variable extension
  (maximum over containing causes) is documented, not part of the original
  set-level definition.
- Blame requires an explicit epistemic state; no probability is invented.
- Probabilistic SCMs are a finite discrete extension with an explicit prior and
  exact enumeration; no continuous variables, sampling or parameter learning.
- Cyclic models are supported only through the isolated `CyclicModel` with
  fixed-point semantics; time-indexed/continuous temporal dynamics and delay
  equations are not implemented.
- Structure learning is limited to deterministic, complete data with a supplied
  topological order; it returns a minimal representation, not necessarily the
  true causal graph, and makes no causality-from-correlation claim.
- First-order/relational models are an isolated layer with finite object domains
  and exhaustive grounding; no general first-order inference, unification,
  recursion, quantifiers, function symbols or open domains.
- Python-function equations cannot be statically checked for undeclared
  dependencies.

## 6. Pending work


- Modified Halpern–Pearl definition, sufficient causation and causal strength.

- Full Chockler–Halpern blame over richer epistemic states.
