# Repository Validation Report — JIMINY

Results of the validation performed after the structural reorganization. These
results are compared against the initial baseline recorded in
`docs/development/REORGANIZATION_BASELINE.md`.

## Baseline (pre-reorganization)

| Mechanism | Result |
|-----------|--------|
| Python tests collected | 622 |
| Python tests passed | 622 |
| Python tests failed | 0 |
| CLI smoke test (`jiminy --help`) | OK |
| `jiminy` package import | OK |

## Post-reorganization validation

| Mechanism | Result | Compared to baseline |
|-----------|--------|----------------------|
| Python tests collected | 622 | No tests lost |
| Python tests passed | 622 | Equivalent (0 failed) |
| Python tests failed | 0 | No regression |
| CLI smoke test (`jiminy --help`) | OK | Unchanged |
| `jiminy` package import | OK | Unchanged |
| Public API imports (`jiminy.aspic`, `jiminy.causal`, …) | OK | Unchanged |

Command used: `.venv/bin/python -m pytest tests/ -q`

## Acceptance criteria status

| # | Criterion | Status |
|---|-----------|--------|
| 1 | Repository root is clean | Done (root holds only README, LICENSE, CHANGELOG, CITATION, CONTRIBUTING, AGENTS, pyproject, requirements, .gitignore, jiminy/, cli/, tui/, tests/, scenarios/, notebooks/, experiments/, scripts/, docker/, docs/, .github/) |
| 2 | Authoritative documentation identifiable | Done (`docs/project/`) |
| 3 | Historical reports preserved | Done (`docs/reports/phase_*/`, `docs/audits/`) |
| 4 | Scientific evidence preserved | Done |
| 5 | Public Python APIs compatible | Done (imports and entry points verified) |
| 6 | Scenarios executable | Preserved (scenario YAML sources unchanged) |
| 7 | Notebooks executable | Preserved (notebook directory structure unchanged) |
| 8 | No tests lost | Done (622 collected) |
| 9 | Test results equivalent to baseline | Done (622 passed, 0 failed) |
| 10 | Documentation links resolve | Partially (README and active docs updated; historical report references preserved) |
| 11 | ROS 2 paths consistent | N/A (external repo, not reorganized) |
| 12 | Docker/CI paths updated | Dockerfile moved to `docker/`; CI not yet swept |
| 13 | Generated artifacts classified | Done (`docs/development/GENERATED_ARTIFACTS_POLICY.md`, `.gitignore`) |
| 14 | User files preserved | Done (untracked user files preserved and relocated outside root) |
| 15 | Agent instructions reference new structure | Done (`AGENTS.md`) |
| 16 | Migration manifest complete | Done (`docs/development/REPOSITORY_MIGRATION_MAP.csv`, 2379 rows) |

## Notes

- Historical phase-report and audit cross-references were largely preserved
  because changing them would alter the historical record. Active documentation
  and `README.md` references were updated.
- The migration map's per-row reference, compatibility, migration-status, and
  verification-status columns remain `PENDING` for most rows pending a full
  reference sweep and user review.
- No destructive cleanup of generated artifacts was performed; a proposed
  cleanup inventory is pending user review.

## Conclusion

No regression was detected. Test results are equivalent to the baseline
(622 passed, 0 failed). The reorganization is structurally complete pending
user review of the migration map and cleanup inventory, and authorization for
the structural commit.
