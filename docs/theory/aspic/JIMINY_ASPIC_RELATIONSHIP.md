# JIMINY–ASPIC+ Relationship Analysis

> Status: working research document. It records formal mappings, assumptions,
> counterexamples and open questions. It does **not** claim that the adapter is
> an equivalence theorem.

## 1. Two different reasoning paradigms

JIMINY is a normative decision engine. Its classical JAIR semantics
(`compute_jiminy`) is a two-phase, greedy, stakeholder-authority procedure:

1. compute the institutional closure `E` of constitutive norms (`tau = c`);
2. derive stakeholder authority from `base_priorities` and contextual
   `meta_priorities`;
3. activate permissions (`tau = p`);
4. greedily select obligations (`tau = r`) by authority, skipping any candidate
   whose head is contrary to an active element.

ASPIC+ is a structured argumentation theory. Arguments are built recursively
from a knowledge base and strict/defeasible rules; attacks are resolved into
defeats by an argument ordering; a Dung semantics then returns extensions.
Acceptance is a property of arguments and conclusions under a selected
semantics.

These are not the same kind of object. JIMINY returns a single greedy tuple
`(E, P, O)`; ASPIC+ can return several extensions. JIMINY's authority is a
property of stakeholders; ASPIC+ preferences are a relation on rules and
premises. Any mapping is therefore a modelling choice, not a definitional
identity.

## 2. Mapping table

The adapter is `jiminy.aspic.integration.from_jiminy` (and
`Jiminy.to_aspic(context)`). The following table summarises the mapping and its
status.

| JIMINY element | ASPIC+ element | Default policy | Status |
|---|---|---|---|
| Brute fact in active context | Axiom (`Kn`) | `context_mode="axiom"` | Faithful to JIMINY's non-attackable context |
| Brute fact in active context | Ordinary premise (`Kp`) | `context_mode="premise"` | Experimental (uncertain context) |
| Constitutive norm `tau=c` | Strict rule | `constitutive_mode="strict"` | Matches monotonic institutional closure |
| Constitutive norm `tau=c` | Defeasible rule | `constitutive_mode="defeasible"` | Legacy all-defeasible mapping |
| Regulative norm `tau=r` | Defeasible rule | `regulative_mode="defeasible"` | Defeasible obligation |
| Permissive norm `tau=p` | Defeasible rule | `permissive_mode="defeasible"` | Approximation of permissions |
| Contrariety `chi` (head attacks head) | Contrariness `\overline{}` | `Contrariness.from_attack_mapping` | Direction reversed correctly |
| Conclusion priority | Rule preference | `preference_mode="conclusion"` | Heuristic: preferred head ⇒ stronger rule |
| Stakeholder authority | Rule preference | `preference_mode="stakeholder"` | Heuristic tie-breaker / authority proxy |
| Both | Combined | `preference_mode="combined"` | Ambiguous; warns |
| `meta_priorities` | Static preferences | derived from active context | Loses context-dependence of the mapping itself |
| No preference information | No preferences | `preference_mode="none"` | Incomparable attacks defeat by "not weaker" |

The default `preference_mode="auto"` selects `conclusion` when only conclusion
priorities are present, `stakeholder` when only authority is present, `combined`
(with an ambiguity warning) when both are present, and `none` otherwise.

### 2.1 Contrariness direction

JIMINY defines `A attacks B` iff `hd(B) in chi(hd(A))`: `chi(head)` is the set
of heads that the head attacks. ASPIC+ defines `A` undermines/rebuts/undercuts
on element `phi` iff `Conc(A) in \overline{phi}`: `\overline{phi}` is the set of
contraries *of* `phi`, i.e. the elements that attack `phi`. The adapter therefore
uses `Contrariness.from_attack_mapping`, which stores `(phi, alpha)` for a
JIMINY edge `alpha -> phi`.

Classical negation is built into the ASPIC+ contrariness relation: for every
literal `phi`, `-phi` is a contradictory of `phi` and vice versa. This is
Definition 2 of Modgil & Prakken (2013/2014) and is not optional in standard
ASPIC+.

## 3. What is preserved, and under which assumptions

### 3.1 Preserved by construction

- **Rule structure**: every norm becomes a named rule with the same body and
  head. Norm ids are preserved when they do not collide with object literals;
  collisions are resolved by a suffix and reported in diagnostics.
- **Contrariety**: every JIMINY attack edge becomes an ASPIC+ attack edge,
  after the direction correction. With `context_mode="axiom"` and
  `constitutive_mode="strict"`, the attack relation on top-level conclusions is
  the same as JIMINY's conclusion-level attack relation for the mapped rules.
- **Institutional closure**: strict constitutive rules reproduce the least
  fixed point of constitutive detachment when their bodies only depend on
  context and constitutive conclusions.
- **Context**: active facts are preserved as axioms or premises, with
  descriptions.

### 3.2 Not preserved in general

- **Greedy selection vs Dung semantics**: JIMINY's `compute_jiminy` selects one
  obligation by authority; ASPIC+ may return multiple preferred extensions and
  therefore no skeptical conclusion. A single greedy outcome cannot in general
  be represented by a unique Dung extension.
- **Permissions**: JIMINY's `P` is an active set used to filter obligations;
  ASPIC+ has no direct permission construct. Mapping permissions to defeasible
  conclusions is an approximation.
- **Meta-priorities**: JIMINY's `meta_priorities` change authority when a fact
  is active. The adapter evaluates them for the given context and freezes the
  result as static rule preferences; the ASPIC+ theory no longer represents the
  conditional escalation itself.
- **Chaining**: `generate_arguments` applies regulative/permissive norms only
  when their bodies are satisfied by the context after constitutive closure;
  `compute_jiminy` can chain obligations and permissions. ASPIC+ chains all
  rules recursively. The adapter exposes `chaining="single_step"` to approximate
  `generate_arguments`, and `chaining="recursive"` (default) to match ASPIC+'s
  recursive construction.
- **Constitutive norms depending on defeasible conclusions**: if a `c`-norm body
  contains a head produced by an `r`/`p` norm, ASPIC+ can use the defeasible
  argument for that head in a strict rule, while JIMINY's institutional closure
  would not. The adapter emits a warning for this case.
- **Explanation**: JIMINY's narrative/causal explanations are not ASPIC+
  argument traces. The ASPIC+ explanation is a structured argument/attack/defeat
  trace and is independently verifiable; it is not a translation of JIMINY's
  explanation.

## 4. Counterexamples

### 4.1 Conclusion priorities versus stakeholder authority

JIMINY scenario:

- context `{w1}`;
- regulative norms `n1: w1 => d1` (stakeholder `A`, conclusion priority 10)
  and `n2: w1 => d2` (stakeholder `B`, conclusion priority 1);
- `chi(d1) = {d2}`, `chi(d2) = {d1}`;
- `base_priorities = {A: 1, B: 5}`, no meta-priorities.

Classical JAIR `compute_jiminy` uses authority, so `B` wins and `O = {d2}`.
With `preference_mode="conclusion"`, ASPIC+ uses the conclusion priorities, so
`n1` is stronger and `d1` is the skeptical conclusion. The outcomes differ.
With `preference_mode="stakeholder"` (or `auto` when only authority is present),
ASPIC+ agrees with JIMINY on this example. The test
`tests/test_aspic_integration_policies.py::test_counterexample_conclusion_preferences_change_jiminy_outcome`
records this divergence.

### 4.2 Greedy selection versus multiple extensions

Take two obligations `d1` and `d2` from different stakeholders, mutually
contrary, with equal authority and no priorities. JIMINY's greedy loop picks one
by a deterministic tie-break (norm id); ASPIC+ has two preferred extensions, so
neither conclusion is skeptically accepted. The adapter cannot recover the
greedy tie-break from the ASPIC+ semantics without an extra policy.

### 4.3 Chained regulative norms

If `r2` has body `{d1}` and `d1` is itself an obligation, `compute_jiminy` can
activate `r2` after `d1` enters `O`; `generate_arguments` cannot, because it only
checks the context closure. ASPIC+ recursive construction activates `r2`. The
adapter exposes both policies and reports dropped rules under `single_step`.

### 4.4 Constitutive norm over a defeasible head

If `c1: d1 => i1` and `r1: w1 => d1`, JIMINY's institutional closure does not
use `d1` unless `d1` is in the context; ASPIC+ can build `i1` from the defeasible
argument for `d1`. The adapter warns, but the mapping is not faithful in this
case.

## 5. When equivalence may hold (conjecture)

Under the following restricted assumptions the mapped theory's skeptical
acceptance of top-level conclusions may coincide with JIMINY's greedy outcome:

1. no `meta_priorities` (static authority);
2. only one preference source is present (either conclusion priorities or
   stakeholder authority, not both);
3. no permissive norms;
4. every constitutive norm body depends only on context and constitutive
   conclusions;
5. the attack graph is such that the greedy authority order yields a unique
   preferred extension (e.g. a total authority order with no cycles);
6. no chaining of regulative norms is required, or the intended JIMINY
   semantics is `compute_jiminy` and the chain is acyclic and authority-ordered.

These are sufficient conditions for a restricted correspondence, not a proof of
equivalence. No formal equivalence theorem is claimed.

A narrower correspondence — authority-only, no meta-priorities, no permissions,
no chaining, a total authority order and symmetric (or empty) contrariances — is
stated, sketched and exhaustively checked for small instances in
[`JIMINY_ASPIC_CORRESPONDENCE.md`](JIMINY_ASPIC_CORRESPONDENCE.md). It remains a
restricted conjecture, not a general theorem.

## 6. Diagnostics

`from_jiminy` stores `theory.metadata["conversion"]` with:

- policy choices (`context_mode`, `constitutive_mode`, `regulative_mode`,
  `permissive_mode`, `preference_mode`, `effective_preference_mode`, `chaining`,
  `transposition`);
- mapped norms and dropped rules;
- warnings (ambiguity, ignored information, constitutive/defeasible interaction,
  context non-attackability, experimental strict modes);
- derived preference pairs and cycle-fallback flag;
- stakeholder priorities and constitutive closure;
- assumptions and unsupported features.

`conversion_diagnostics(theory)` returns this dictionary. The CLI command
`python -m cli.aspic_cli convert` prints both the theory and the diagnostics.

## 7. Limitations and open questions

- No formal equivalence proof; the restricted conjecture in Section 5 is not
  established.
- JIMINY's greedy tie-breaking is not represented in Dung semantics.
- Permission semantics is approximated, not modelled.
- Meta-priority escalation is frozen for the given context.
- The adapter does not translate JIMINY's narrative/causal explanations.
- Open question: can the greedy authority order be encoded as a total argument
  ordering that yields a unique preferred extension under stated conditions?
- Open question: is there a faithful ASPIC+ encoding of permissions and
  obligation filtering?
- Open question: how should stakeholder authority be represented when multiple
  stakeholders issue conflicting norms with dynamic authority?

## 8. References

- Liao, B., Pardo, P., Slavkovik, M., & van der Torre, L. (2023). *The Jiminy
  Advisor: Moral Agreements among Stakeholders Based on Norms and Argumentation.*
  Journal of Artificial Intelligence Research.
- Modgil, S., & Prakken, H. (2014). *The ASPIC+ framework for structured
  argumentation: a tutorial.* Argument & Computation 5(1), 1–46.
- Modgil, S., & Prakken, H. (2013). *A general account of argumentation with
  preferences.* Artificial Intelligence 195, 361–397.
- Dung, P. M. (1995). *On the acceptability of arguments and its fundamental role
  in nonmonotonic reasoning, logic programming and n-person games.* Artificial
  Intelligence 77(2), 321–357.
