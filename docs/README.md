# Documentation

This directory contains the JIMINY documentation, organized by purpose.

```text
docs/
├── README.md
├── project/            # Authoritative project governance
├── architecture/       # System architecture
├── theory/             # Formal and scientific foundations
│   ├── normative/
│   ├── aspic/
│   ├── causal/
│   └── integration/
├── capabilities/       # Capability documentation
│   ├── decision/
│   ├── reasoning/
│   ├── accountability/
│   ├── explainability/
│   ├── verification/
│   └── visualization/
├── ros2/               # ROS 2 integration docs
├── user_guide/         # User guide (notebooks, scenarios)
│   ├── notebooks/
│   └── scenarios/
├── research/           # Research positioning and manuscripts
├── audits/             # Independent audit reports
├── releases/           # Release manifests
├── development/        # Development records (baseline, migration map, reports)
├── reports/            # Implementation and experimental reports
│   └── phase_*/        # Historical phase reports
└── assets/             # Documentation figures and images
```

## Authoritative documents

Project governance (one authoritative current status and roadmap):

- `docs/project/JIMINY_PROJECT_STATUS.md`
- `docs/project/JIMINY_MASTER_ROADMAP.md`
- `docs/project/JIMINY_REQUIREMENTS_MATRIX.csv`
- `docs/project/JIMINY_CONTRIBUTION_MATRIX.md`

Historical roadmaps and reports are preserved under `docs/reports/` and
`docs/audits/` and must not be silently rewritten.

## Navigation

- Scientific foundations: `docs/theory/`
- Capabilities: `docs/capabilities/`
- ROS 2: `docs/ros2/`
- User guide: `docs/user_guide/`
- Development records: `docs/development/`

Documentation links are relative and resolve without OpenCode. When moving
files, update references in Markdown, notebooks, Python, YAML, JSON, shell
scripts, Dockerfiles, and CI workflows, and record the change in
`docs/development/REPOSITORY_MIGRATION_MAP.csv`.
