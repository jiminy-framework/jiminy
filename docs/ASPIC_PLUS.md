# ASPIC+ in JIMINY

This document describes the opt-in ASPIC+ subsystem added to JIMINY. The
existing Jiminy/JAIR engine is unchanged; the ASPIC+ implementation lives in
`jiminy/aspic/` and is reachable through `Jiminy.to_aspic(context)` or directly
through the `jiminy.aspic` package.

## 1. Formal variant

The implementation follows the core definitions of:

> Modgil, S., & Prakken, H. (2014). *The ASPIC+ framework for structured
> argumentation: a tutorial*. Argument & Computation, 5(1), 1–46.

Implemented elements:

- ground literals with classical negation (`-a`, `¬a` accepted as input);
- an explicit contrariness function over literals and defeasible rule names;
- strict rules (`->`) and named defeasible rules (`=>`);
- knowledge base split into axioms (`Kn`) and ordinary premises (`Kp`);
- partial preferences over defeasible rules and ordinary premises;
- recursive argument construction with premises, conclusion, subarguments,
  top rule, all rules, all defeasible rules and last defeasible rules (`LDR`);
- undermining, rebutting and undercutting attacks with witness traceability;
- defeat resolution using last-link or weakest-link orderings;
- abstract argumentation framework `(A, Defeats)` with argument IDs;
- conflict-free, admissible, complete, grounded, preferred, stable and naive
  semantics;
- skeptical and credulous acceptance for arguments and conclusions;
- rationality-postulate checks with explicit preconditions;
- structured explanations, sensitivity analysis, JSON/YAML serialization and
  DOT graph export;
- a Jiminy adapter.

### 1.1 Variant choices

- **Classical negation** is built in: for every literal `phi`, `-phi` is a
  contradictory of `phi` and vice versa (Modgil & Prakken Definition 2). Set
  `Contrariness(..., include_contradictories=False)` for a purely explicit
  relation in low-level experiments.
- **Asymmetric contrariness** is supported. One-way contraries yield
  preference-independent attacks; contradictories yield preference-dependent
  attacks.
- **Undercutting** attacks are defeats independently of preference by default.
  Set `undercut_independent=False` to resolve them through preferences.
- **Contrary rebuts/undermines** are preference-independent (Definition 9),
  even when the attacker is strictly weaker.
- **Rebutting** is restricted to defeasible top-rule conclusions by default.
  Set `rebut="unrestricted"` to also allow rebuttals of defeasible arguments
  whose top rule is strict.
- **Incomparability** follows the ASPIC+ “not weaker” reading: if the attacker
  is not strictly weaker than the attacked subargument, the attack becomes a
  defeat.
- **Set comparisons**: elitist implements Definition 19 of Modgil & Prakken
  (2013): an element of the left set is strictly weaker than every element of
  the right set. Democratic implements the corresponding ∀∃ condition.
- **Cycles** are rejected by default (`cycle_policy="reject"`). A finite
  quotient mode (`cycle_policy="quotient"`) is available for experimentation,
  and `cycle_policy="unroll"` allows bounded unrolling. Limits always raise an
  explicit error; quotient/unroll results are marked incomplete.
- **Transposition closure** can be enabled with `transposition=True`; generated
  strict rules carry provenance and an explicit limit.
- **Language** is propositional/ground-literal in the core. An optional,
  isolated first-order layer (`jiminy.aspic.first_order`) provides terms,
  unification and safe grounding; it is not wired into the core semantics (see
  §3.6).

## 2. Architecture

```
jiminy/aspic/
├── language.py       Literal, Rule, StrictRule, DefeasibleRule, KnowledgeBase, Contrariness
├── arguments.py      Argument, ArgumentBuilder, cycle/limit errors
├── preferences.py    PreferenceRelation, set_less, is_weaker
├── attacks.py        Attack, Defeat, find_attacks, resolve_defeats
├── semantics.py      conflict-free/admissible/complete/grounded/preferred/stable/naive
├── backends.py       reference/native/optional-SAT semantics backends
├── theory.py         ArgumentationTheory, ArgumentationFramework, AcceptanceResult
├── explanations.py   structured explanations, verification and sensitivity analysis
├── serialization.py  dict/JSON/YAML/DOT export
├── integration.py    from_jiminy adapter with policies and diagnostics
└── first_order.py    optional isolated terms, unification, safe grounding
```

The structured layer constructs arguments and attacks; the abstract layer
evaluates defeats with Dung semantics. This separation mirrors ASPIC+.

## 3. Data model

### 3.1 Literals and rules

```python
from jiminy.aspic import DefeasibleRule, KnowledgeBase, Literal, StrictRule

a = Literal("a")
not_a = a.negated

kb = KnowledgeBase(axioms={"a"}, premises={"b"})
strict = StrictRule("s1", ["a", "b"], "c")
defeasible = DefeasibleRule("d1", ["b"], "d")
```

`Rule.antecedents` is sorted and deduplicated. Rule names must be unique inside
a theory and must not collide with object literals.

### 3.2 Knowledge base

`KnowledgeBase(axioms=..., premises=..., premise_descriptions=...)` keeps
axioms and ordinary premises disjoint. Ordinary premises are attackable by
undermining; axioms are not.

### 3.3 Contrariness

```python
from jiminy.aspic import Contrariness

c = Contrariness([("a", "-a"), ("-a", "a"), ("d1", "d2")])
c.of("a")                    # {"-a"}  (contraries of a)
c.is_contrary("d1", "d2")    # True: d2 is a contrary of d1
c.is_contradictory("a", "-a")  # True
```

`pairs` contains `(source, target)` meaning `target` is a contrary of `source`
(`target in \overline{source}`). This is the ASPIC+ direction: an argument `A`
attacks on element `phi` when `Conc(A) in \overline{phi}`.

Classical negation is built in, so `a` and `-a` are always mutual
contradictories. Asymmetric contrariness is supported: a pair `("a", "b")`
without `("b", "a")` makes `b` a one-way contrary of `a`. Use
`Contrariness.from_attack_mapping` when importing a JIMINY-style
`attacker -> attacked` map.

### 3.4 Arguments

`Argument` records:

- `conclusion`
- `premises` and `ordinary_premises`
- `children` and `subarguments` (including itself)
- `top_rule`
- `rules`, `defeasible_rules`, `last_defeasible_rules`
- `depth`
- deterministic `id`
- `is_strict`, `is_firm`, `structure`

### 3.5 Attacks and defeats

`Attack` records `attacker`, `target`, `witness`, `kind`
(`undermine`/`rebut`/`undercut`), `element` and `preference_independent`.
`Defeat` wraps a successful attack with the preference reason.

### 3.6 First-order layer (optional, isolated)

`jiminy.aspic.first_order` is an opt-in module that is **not** wired into the
ground semantics. It provides:

- terms: `Constant`, `Variable`, `Function`;
- `Atom` (predicate over terms) and `FirstOrderRule` / `GroundRule`;
- syntactic unification `unify_terms` / `unify_atoms`, with an occurs check;
- `safe_ground(rules, facts, max_groundings, max_attempts)`, which grounds rules
  against a finite set of ground facts by unification;
- `to_literal(atom)`, the only bridge: a ground atom becomes a propositional
  `Literal`.

Supported fragment and limitations:

- finite, function-symbol terms; no sorts, equality, arithmetic or resolution;
- grounding only matches the supplied facts; it never invents new terms;
- rules must be **safe** (every consequent variable occurs in an antecedent);
  unsafe rules raise `FirstOrderError`;
- facts must be ground;
- explicit limits raise `FirstOrderLimit` (no partial result);
- the ground propositional core (`language.py`, `arguments.py`, ...) is
  unchanged and does not depend on this module.

## 4. Interfaces

```python
from jiminy.aspic import ArgumentationTheory

theory = ArgumentationTheory(
    knowledge_base=kb,
    rules=[strict, defeasible],
    contrariness=c,
    rule_preferences=[("d2", "d1")],
    premise_preferences=[("b", "a")],
)
```

`ArgumentationTheory(..., transposition=True)` closes strict rules under
transposition; generated rules carry provenance in
`theory.metadata["transposition"]`.

Main methods:

- `theory.build_arguments(...)`; `ArgumentBuilder.build_result(...)` returns an
  `ArgumentConstructionResult` with explicit completeness diagnostics
- `theory.attacks(arguments=None, rebut="restricted")`
- `theory.defeats(arguments=None, attacks=None, ordering="last_link", comparison="elitist", undercut_independent=True)`
- `theory.framework(...)`
- `theory.extensions(semantics, ..., backend="reference"|"native"|"sat")`
- `theory.acceptance(semantics, ..., backend=...)`
- `theory.rationality_postulates(extension, semantics=None)`
- `theory.rationality_postulates_all(semantics)`,
  `theory.postulate_holds_for_all_extensions(postulate, semantics)`
- `theory.all_conflict_free_sets(...)`
- `theory.grounded_extension()`, `preferred_extensions()`, `stable_extensions()`, etc.

`AcceptanceResult` provides:

- `extensions`
- `skeptical_arguments`, `credulous_arguments`
- `skeptical_conclusions`, `credulous_conclusions`
- `status` and `conclusion_status`
- `no_extensions`, `extensions_exist`
- `is_skeptically_accepted(value)`, `is_credulously_accepted(value)`
- `is_vacuously_skeptically_accepted(value)` (explicit vacuous-truth
  convention; the default engineering convention is "nothing accepted when no
  extension exists")

## 5. Complete example

```python
from jiminy.aspic import (
    ArgumentationTheory,
    Contrariness,
    DefeasibleRule,
    KnowledgeBase,
    explain_conclusion,
)

theory = ArgumentationTheory(
    KnowledgeBase(axioms={"obstacle", "moving"}),
    [
        DefeasibleRule("d1", ["obstacle"], "danger"),
        DefeasibleRule("d2", ["danger", "moving"], "stop"),
        DefeasibleRule("d3", ["moving"], "move"),
    ],
    contrariness=Contrariness([("stop", "move"), ("move", "stop")]),
    rule_preferences=[("d2", "d3")],
)

result = theory.acceptance("preferred")
print(result.is_skeptically_accepted("stop"))   # True
print(result.is_skeptically_accepted("move"))   # False

info = explain_conclusion(theory, "stop", semantics="preferred")
print(info["supporting_premises"])              # ['moving', 'obstacle']
print(info["applied_rules"])                    # ['d1', 'd2']
print(info["narrative"])
```

The explanation is derived from the actual argument set, attack/defeat
relation and selected semantics. It is not a free-text claim.

## 6. Semantics

| Semantics | Implementation |
|---|---|
| conflict-free | all conflict-free sets (defeat-based) |
| admissible | conflict-free and self-defending sets |
| complete | admissible sets containing every argument they defend |
| grounded | least fixed point of the characteristic function |
| preferred | maximal admissible sets, kept separate |
| stable | conflict-free sets defeating every argument outside |
| naive | maximal conflict-free sets |

Acceptance is computed skeptically (intersection of extensions) and credulously
(union of extensions). When no extension exists, `no_extensions` is True and
nothing is accepted under the engineering convention; the vacuous-truth reading
is available explicitly through `is_vacuously_skeptically_accepted`.

## 7. Rationality postulates

`theory.rationality_postulates(extension)` checks:

- closure under subarguments;
- closure under strict rules;
- direct consistency;
- indirect consistency.

It also reports preconditions:

- strict rules closed under transposition;
- knowledge-base consistency;
- emptiness of preferences.

`rationality_postulates_all(semantics)` checks every computed extension and
reports whether each postulate holds for all of them. This is still an empirical
check over a finite theory, not a proof for a class of theories. Set
`transposition=True` to close strict rules under transposition automatically
(with provenance and a limit).

Postulates are not claimed to hold universally; the returned report makes the
hypotheses and failures explicit.

## 8. Serialization and visualization

```python
from jiminy.aspic.serialization import (
    framework_to_json,
    theory_from_json,
    theory_to_json,
    theory_to_yaml,
    write_dot,
)

json_text = theory_to_json(theory)
restored = theory_from_json(json_text)
yaml_text = theory_to_yaml(theory)

framework = theory.framework()
write_dot(framework, "aspic.dot")
```

DOT output contains argument nodes and defeat edges.

### 8.1 Explanation verification

```python
from jiminy.aspic import explain_conclusion, verify_explanation

info = explain_conclusion(theory, "a", semantics="preferred")
verification = verify_explanation(theory, info)
assert verification["verified"] in (True, False)
print(verification["errors"])
```

`explain_conclusion` produces a structured explanation with `verifiable=True`
but `verified=False` until verification is run. Pass `verify=True` to run the
verifier immediately. The verifier independently re-checks premises, rules,
arguments, attacks, defeats, preference decisions, extension validity and
acceptance status. It detects manipulated explanations (wrong premises, invalid
rules, fabricated attacks, invalid extensions, unsupported conclusions).

## 9. Jiminy integration

```python
from jiminy.yaml_loader import load_scenario
from jiminy.engine import Jiminy

(scenario, norms, contrariness, priorities, *rest) = load_scenario(
    "scenarios/agrobot.yaml"
)
jim = Jiminy(norms, contrariness, priorities)
aspic = jim.to_aspic(scenario)
```

Mapping (see `docs/JIMINY_ASPIC_RELATIONSHIP.md` for the full analysis):

- constitutive norms (`tau=c`) become strict rules by default, matching
  JIMINY's monotonic institutional closure; regulative/permissive norms become
  defeasible rules;
- active context facts become ASPIC+ axioms (or ordinary premises with
  `context_mode="premise"`);
- JIMINY contrariety is imported with `from_attack_mapping`, reversing its
  direction into ASPIC+'s `\overline{}`;
- preferences are selected by `preference_mode` (`auto` by default): conclusion
  priorities, stakeholder authority, combined, or none; ambiguous cases warn;
- `chaining="recursive"` (default) or `"single_step"` controls whether
  regulative/permissive norms may chain;
- conversion diagnostics are stored in `theory.metadata["conversion"]` and
  returned by `conversion_diagnostics(theory)`.

This is a best-effort integration with explicit policies, not a formal
equivalence proof. No equivalence theorem is claimed.

## 10. Limits and errors

- `ArgumentConstructionLimit` — argument/candidate/depth limit exceeded.
- `CyclicArgumentError` — cyclic derivation detected with `cycle_policy="reject"`.
- `SemanticsLimit` — subset enumeration exceeds `max_subsets`.
- `BackendLimit` — a backend enumeration exceeds `max_subsets`.
- `BackendUnavailable` — an optional backend dependency (e.g. `pysat`) is absent.

Defaults:

- `max_arguments=10000`
- `max_candidates=200000`
- `max_depth=64`
- `max_subsets=1_000_000`
- `transposition_limit=1000`

These limits raise errors; no partial result is silently presented as complete.
`ArgumentBuilder.build_result()` and `diagnostics()` expose `complete`,
`cycle_detected`, `limit_reached`, `policy` and `reason`.

## 11. Installation

No new dependencies are required beyond the existing `requirements.txt`
(`pyyaml` is already used). Run from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 12. Execution and validation

```bash
# Full suite
.venv/bin/python -m pytest -q

# ASPIC+ tests only
.venv/bin/python -m pytest tests/test_aspic_*.py -q

# Reproducible benchmark (JSON and CSV)
.venv/bin/python scripts/benchmark_aspic.py --sizes 5 10 15 20 --repeat 3 \
    --output results.json --csv results.csv

# CLI
python -m cli.aspic_cli validate theory.json
python -m cli.aspic_cli semantics theory.json --semantics preferred --backend native
python -m cli.aspic_cli explain theory.json --conclusion a --semantics preferred --verify
python -m cli.aspic_cli export-dot theory.json --output theory.dot
python -m cli.aspic_cli convert scenarios/agrobot.yaml --context w1 w4
```

The semantics are differentially validated against an independent reference
evaluator in `tests/reference_semantics.py`; the native backend is compared with
the reference exhaustively for all directed graphs on up to three arguments.

The implementation is exercised by:

- `tests/test_aspic_language.py`
- `tests/test_aspic_arguments.py`
- `tests/test_aspic_attacks.py`
- `tests/test_aspic_semantics.py`
- `tests/test_aspic_explanations.py`
- `tests/test_aspic_integration.py`
- `tests/test_aspic_literature.py`
- `tests/test_aspic_postulates.py`

## 13. Limitations

- The core uses ground propositional literals only. An optional isolated
  first-order layer provides terms, unification and safe grounding (§3.6), but
  it is not integrated into the core semantics and has no sorts, equality,
  arithmetic or resolution.
- Transposition closure is optional (`transposition=True`) and limited; it is
  not applied by default.
- Complete/preferred/stable/naive enumeration is exponential and guarded by
  `max_subsets`. The native backend avoids the full powerset but remains
  exponential in the worst case.
- Cyclic theories are rejected by default; quotient/unroll modes are experimental
  finite approximations marked incomplete.
- The optional SAT backend requires the external `python-sat` package; absence
  is reported explicitly.
- The Jiminy adapter is a policy-driven mapping, not a formal equivalence
  theorem. Its diagnostics list assumptions and unsupported features.
- Explanation verification is structural and semantic, not cryptographic, and
  its local extension validation is exponential for large theories.
- The TUI has text panels for the ASPIC+ framework (`a`), an optional causal
  model loaded from JSON (`c`) and a side-by-side explanation view (`x`). They
  are ASCII text, not rendered images, and the explanation view uses the first
  accepted conclusion and a default exogenous assignment; DOT/JSON export and
  the CLI remain available.
