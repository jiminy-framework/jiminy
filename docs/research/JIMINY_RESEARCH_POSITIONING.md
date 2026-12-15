# JIMINY Research Positioning

> Phase IV §14. This is a **structured positioning document**, not a systematic
> literature review. No scientific-novelty claim is made. Claims marked
> *hypothesis* or *conjecture* are not established results. A full systematic
> review (databases, search strings, inclusion criteria) is required before any
> novelty claim.

## 1. What JIMINY is

An engineering framework that combines three independent reasoning paradigms —
normative reasoning (Jiminy/JAIR), ASPIC+ structured argumentation, and finite
structural causal models — with explicit bridges, an optional decision engine,
accountability/provenance and reproducibility. Its contribution is primarily
**engineering integration and verification**, not a new formal semantics.

## 2. Established methods (selected)

| Area | Established work |
|---|---|
| Normative multi-agent systems | Shoham & Tennenholtz; Boella & van der Torre; Ågotnes et al. |
| Normative reasoning / JAIR model | Liao, Pardo, Slavkovik & van der Torre (2023), *The Jiminy Advisor* |
| Structured argumentation | Modgil & Prakken (2013, 2014); ASPIC+ |
| Abstract argumentation | Dung (1995) |
| Causal models | Pearl (2009); Halpern & Pearl (2005); Halpern (2016) |
| Actual causation variants | Halpern (2015, arXiv:1505.00162); Halpern & Hitchcock (2015) |
| Responsibility and blame | Chockler & Halpern (2004) |
| Causal explanation | Halpern & Pearl (2005); Woodward (2003) |
| Argumentative explanation | Modgil & Prakken; explanation in argumentation (e.g., Fan & Toni) |
| Counterfactual explanation | Wachter et al. (2017); Pearl (2009); Halpern (2016) |
| Explainable AI / HRI | trust-in-automation (Jian et al. 2000); XAI surveys |
| Robot accountability / runtime assurance | runtime assurance literature; safety monitors; norm-aware robotics |
| Causal discovery | Spirtes, Glymour & Scheines (2000); Pearl (2009) |

This list is indicative; it is not exhaustive and was not produced by a
systematic review.

## 3. Comparable frameworks (indicative)

- ASPIC+ implementations and argumentation reasoners (e.g., the ASPIC+ tool
  ecosystem) for structured argumentation.
- Causal inference libraries for SCMs and counterfactuals.
- Normative MAS platforms and norm-aware robot architectures.
- Runtime assurance / safety-monitor frameworks for autonomous systems.

A direct comparison would require a controlled experimental study (see
`JIMINY_EXPERIMENTAL_PROTOCOL.md`); none is claimed here.

## 4. Engineering contributions (defensible)

1. An independently audited finite ASPIC+ subsystem with an independent Dung
   reference evaluator and explanation verifier.
2. An independently audited finite causal subsystem with original and updated
   Halpern–Pearl causation, responsibility, blame, verification and differential
   tests.
3. Explicit, policy-driven bridges between the paradigms, with documented
   preserved/lost information and counterexamples.
4. A restricted JIMINY–ASPIC+ correspondence (symmetric family) and a new
   authority-respecting asymmetric restricted result (exhaustively checked for
   3 and 4 heads; see `JIMINY_FORMAL_INTEGRATION.md`).
5. An optional decision engine that abstains on incomparable actions and records
   policy, criteria and evidence.
6. Accountability provenance with replay and tamper detection, with explicit
   integrity limits.
7. A reproducible scenario/benchmark foundation.

These are engineering and verification contributions; they are not claims of new
mathematical results.

## 5. Potential scientific contributions (hypotheses, not established)

- **H-A:** A restricted correspondence theorem for JIMINY↔ASPIC+ under
  authority-respecting attacks, for arbitrary head counts. *Conjecture*; only
  small-instance exhaustive checks exist.
- **H-B:** Soundness conditions for composing structural and argumentative
  counterfactuals (C32). *Hypothesis*; no composition semantics is claimed.
- **H-C:** A faithful ASPIC+ encoding of permissions and obligation filtering.
  *Open*.
- **H-D:** Empirical benefit of combined causal+argumentative explanations for
  human-robot trust calibration. *Hypothesis*; no human-subject data (C33
  blocked).

## 6. Research gaps

- No systematic literature review; novelty claims are unsupported.
- No general correspondence theorem between mechanisms and rules.
- No faithful permission encoding in ASPIC+.
- No representation of JIMINY's greedy tie-break in Dung semantics.
- No dynamic meta-priority escalation as an argument ordering.
- No empirical HRI validation.
- No continuous/statistical causal inference or causal discovery beyond a
  limited deterministic learner.
- No temporal planning or multi-step decision-making.

## 7. Formal conjectures

1. **Conjecture R (symmetric family).** Under C1–C6 of
   `JIMINY_ASPIC_CORRESPONDENCE.md`, JIMINY obligations equal skeptical
   acceptance. Small-instance verified, not proved in general.
2. **Conjecture R′ (authority-respecting asymmetric family).** Under C1–C7 of
   `JIMINY_FORMAL_INTEGRATION.md`, the correspondence holds. Exhaustively
   verified for 3 and 4 heads; not proved for arbitrary sizes.
3. **Non-reducibility (H4).** A `do`-counterfactual is not reducible to
   premise-removal counterfactuals. Argued in
   `ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`.

## 8. Experimental hypotheses

See `docs/JIMINY_EXPERIMENTAL_PROTOCOL.md` (configurations C0–C5, metrics) and
`docs/HRI_EVALUATION.md` (H-E1…H-E4, blocked pending ethics approval).

## 9. Status

Positioning document only. A systematic review and a controlled evaluation are
required before any scientific-novelty claim. The repository should be described
as an **engineering and verification framework** for integrated normative,
argumentative and causal reasoning.
