# JIMINY Architecture and Unified Conceptual Model

> Phase IV §5–§6. This document defines the shared conceptual vocabulary of the
> framework and maps it to the three reasoning engines. It deliberately does
> **not** collapse distinct formal concepts into one abstraction; shared
> interfaces are introduced only where they are semantically justified.

## 1. Architectural layers

```
┌───────────────────────────────────────────────────────────────┐
│ Presentation:  cli/ (jiminy, aspic, causal), tui/             │
├───────────────────────────────────────────────────────────────┤
│ Coordination:  jiminy/decision/  (optional decision engine)   │
│                jiminy/causal/coordination.py (two-step CF)    │
├───────────────────────────────────────────────────────────────┤
│ Paradigms (independent, opt-in):                              │
│   normative  jiminy/engine.py                                 │
│   ASPIC+     jiminy/aspic/                                    │
│   causal     jiminy/causal/                                   │
├───────────────────────────────────────────────────────────────┤
│ Bridges:  aspic/integration.py, causal/aspic_bridge.py,       │
│           causal/normative.py                                 │
├───────────────────────────────────────────────────────────────┤
│ Shared primitives: Literal, Variable, StructuralEquation,      │
│                    Norm, Argument, ActionResult, AuditTrail    │
└───────────────────────────────────────────────────────────────┘
```

The three paradigms are **independent**. The bridges are policy-driven
engineering operations, not equivalence theorems (see
`JIMINY_FORMAL_INTEGRATION.md`). The decision engine coordinates them; it does
not replace them.

## 2. Unified conceptual model

The table records, for every concept, its representation in each paradigm. Where
a concept exists in only one paradigm, the other cells say "not modelled" — this
is intentional.

| Concept | Normative (JIMINY) | ASPIC+ | Causal |
|---|---|---|---|
| Observation | context fact | axiom/premise (policy) | endogenous value + abduction |
| Fact | `context` string (`w1`) | literal | variable assignment |
| Event | not modelled (point-in-time context) | argument occurrence | world / intervention outcome |
| Action | not a first-class object; a scenario input | not modelled | intervention `do(X=x)` |
| Agent | implicit in the scenario | implicit (no agent model) | not modelled |
| Stakeholder | `Norm.stakeholder` + authority | rule preference proxy (policy) | not modelled |
| Norm | `Norm(body, head, tau, stakeholder)` | rule + preference | not modelled |
| Obligation | `tau="r"`, head in `O` | defeasible conclusion | not modelled |
| Prohibition | contrary of an obligation | contrary literal | not modelled |
| Permission | `tau="p"`, head in `P` | approximated as defeasible conclusion | not modelled |
| Preference | `base_priorities`, `meta_priorities`, `priorities` | `PreferenceRelation` | not modelled |
| Argument | `Argument(premises, conclusion, origin_norm)` | recursive argument with subarguments | not modelled |
| Attack | `chi` (contrariness) | undermine/rebut/undercut | not modelled |
| Defeat | priority-based defeat | attack + ordering → defeat | not modelled |
| Causal variable | not modelled | not modelled | `Variable(name, domain, exogenous)` |
| Causal mechanism | not modelled | not modelled | `StructuralEquation` |
| Intervention | not modelled | not modelled | `do` / `evaluate(interventions=...)` |
| Outcome | accepted/rejected conclusions | extension membership | predicted/observed value |
| Decision | `(E, P, O)` tuple | acceptance status | `ActionResult` / `Decision` |
| Evidence | active facts, priorities | KB, rules, preferences | exogenous context, observations |
| Explanation | narrative / causal trace | argument/attack/defeat trace | cause + witness + responsibility |

## 3. Where concepts must not be conflated

| Conflation to avoid | Why |
|---|---|
| Structural equation ≡ logical rule | A mechanism is a function; a rule is an inference licence. |
| Causal dependency ≡ argumentative attack | One is counterfactual dependence; the other is conflict. |
| Causal claim ≡ causal mechanism | A claim is an arguable conclusion; a mechanism generates outcomes. |
| Argument acceptance ⇒ causation | Acceptance is about support/defeat, not about what would happen. |
| Norm ≡ causal mechanism | Norms prescribe; mechanisms produce. |
| Causal responsibility ≡ moral/legal/institutional responsibility | Different notions; the accountability layer states this explicitly. |
| Observation ≡ intervention | Observing `X=x` and setting `X=x` are different operations. |

## 4. Shared interfaces (semantically justified)

Only a small set of shared interfaces is introduced, and each has a clear
semantics:

| Interface | Justification |
|---|---|
| `Literal` (ASPIC+) ↔ string facts (JIMINY) | Both are ground propositional symbols; the adapter maps strings to literals. |
| `Variable`/`StructuralEquation` (causal) | Shared by the acyclic core and the cyclic/relational layers; not shared with argumentation. |
| `ActionResult` (causal → normative) | A structured record of a causal prediction plus a normative evaluation; the causal and normative steps remain separate calls. |
| `Decision` (decision engine) | Coordinates the above; carries policy, criteria, Pareto frontier and provenance. |
| `AuditTrail` (accountability) | Append-only hash chain over decision records; independent of the reasoning paradigms. |

No shared interface asserts that two paradigms compute the same thing.

## 5. Data flow of a decision

```
context ──► JIMINY engine ──► (E,P,O)
   │
   ├── causal model ──► do(action) ──► predicted world ──► JIMINY facts ──► (E,P,O)
   │                                                        │
   │                                                        └──► NormStatus / ActionResult
   │
   └── candidate actions ──► decision engine ──► criteria ──► Pareto frontier
                                                        │
                                                        ├── policy = pareto_unique → select / abstain
                                                        └── provenance / AuditTrail → replay
```

The decision engine's default policy abstains on incomparable actions; a
`lexicographic` policy resolves them explicitly and records that it did so.

## 6. Module map

| Concern | Module |
|---|---|
| Normative reasoning | `jiminy/engine.py`, `jiminy/norms.py`, `jiminy/arguments.py`, `jiminy/yaml_loader.py` |
| ASPIC+ | `jiminy/aspic/` |
| Causal | `jiminy/causal/` |
| Decision | `jiminy/decision/` |
| Bridges | `jiminy/aspic/integration.py`, `jiminy/causal/aspic_bridge.py`, `jiminy/causal/normative.py`, `jiminy/causal/coordination.py` |
| Explanation | `jiminy/explanation/` |
| Visualization | `jiminy/visualization/graph.py`, `jiminy/visualization/views.py` |
| Scenarios and reports | `jiminy/scenario/` |
| Evaluation | `jiminy/evaluation/` |
| Presentation | `cli/main.py`, `cli/aspic_cli.py`, `cli/causal_cli.py`, `tui/` |
| Accountability | `jiminy/causal/normative.py` (`decision_provenance`, `AuditTrail`, `replay_decision`) |

## 7. Invariants

1. The three paradigms remain independent; bridges are explicit and documented.
2. No bridge claims general equivalence.
3. Causal responsibility is never equated with moral/legal/institutional
   responsibility.
4. The decision engine does not silently resolve incomparable actions.
5. Explanations are generated and verified separately; verification is
   recomputation-based, not an external oracle.
6. A hash chain is tamper-evident, not immutable or authenticating.

## 8. Open architectural questions

- A correspondence theorem between mechanisms and rules (open).
- A faithful encoding of permissions and obligation filtering (open).
- ROS 2 adapter boundaries and timing constraints (see
  `JIMINY_ROS2_INTEGRATION.md`).

## 9. Phase V consolidation layers

Phase V adds four cross-cutting layers without merging the reasoning
paradigms' semantics:

| Layer | Module | Responsibility |
|---|---|---|
| Unified explanation | `jiminy/explanation/` | versioned representation, generation, verification, rendering, migration |
| Unified visualization | `jiminy/visualization/graph.py`, `views.py` | backend-independent graph representation and twelve views |
| Scenario files and reports | `jiminy/scenario/` | versioned scenario schema, loader, runner, artifact generation |
| Evaluation | `jiminy/evaluation/` | C0–C5 ablations, seeds, environment capture, timing/memory, JSON/CSV |

The consolidated CLI (`cli/main.py`) is the single presentation entry point;
the legacy visualizers and ASPIC+/causal CLIs remain available for backwards
compatibility.

### 9.1 Shared interfaces versus shared inference

The new layers share **interfaces and data contracts**, not inference
implementations:

- the explanation envelope is shared, but each kind carries a typed payload
  produced by its own engine;
- the graph representation is shared, but nodes/edges are populated from the
  actual engine results;
- the scenario schema is shared, but it only *describes* inputs and expected
  properties, not a unified reasoning algorithm.

### 9.2 Boundaries introduced in Phase V

| Boundary | Rule |
|---|---|
| Explanation generation vs verification vs rendering | separate modules; verification never trusts a status flag |
| Attack vs defeat | distinct edge types and distinct explanation fields |
| Causal dependency vs argumentative support | causal edges only from the structural model |
| Simulation vs empirical evidence | all scenario/evaluation results are labelled `simulated` |
| Scenario definition vs test implementation | persisted YAML files are independent of the test suite |

### 9.3 Duplication addressed incrementally

- New code uses the unified graph representation instead of duplicating DOT
  generation; the legacy visualizers are retained for compatibility.
- Explanations are adapted into one versioned schema instead of three
  uncoordinated dictionaries; the engines themselves are unchanged.
- The legacy `cli/jiminy_cli.py` no longer executes at import time.
- `pyproject.toml` is the authoritative packaging configuration; the new
  packages are declared there.

### 9.4 Remaining coupling (documented, not forced)

- `jiminy/engine.py` and `jiminy/aspic/semantics.py` still implement Dung-style
  semantics for different object models; they are not merged.
- `causal/normative.py` `rank_actions` remains a documented heuristic distinct
  from the decision engine.
- Bridges remain policy-driven engineering operations, not equivalence
  theorems.
