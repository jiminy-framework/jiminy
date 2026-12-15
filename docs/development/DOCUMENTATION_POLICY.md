# Documentation Policy — JIMINY

Policy for the organization, authorship, and maintenance of JIMINY
documentation.

## Documentation hierarchy

Documentation lives under `docs/` and is organized by purpose:

- `docs/project/` — authoritative project governance (status, roadmap, requirements matrix, contribution matrix).
- `docs/architecture/` — system architecture.
- `docs/theory/{normative,aspic,causal,integration}/` — formal and scientific foundations.
- `docs/capabilities/{decision,reasoning,accountability,explainability,verification,visualization}/` — capability documentation.
- `docs/ros2/` — ROS 2 integration documentation.
- `docs/user_guide/{notebooks,scenarios}/` — user guide.
- `docs/research/` — research positioning and manuscripts.
- `docs/audits/` — independent audit reports.
- `docs/releases/` — release manifests.
- `docs/development/` — development records (baseline, migration map, reports, policies).
- `docs/reports/phase_*/` — historical phase reports.
- `docs/assets/` — documentation figures and images.

## Authoritative vs historical

- Maintain **one authoritative current project status** (`docs/project/JIMINY_PROJECT_STATUS.md`) and **one authoritative master roadmap** (`docs/project/JIMINY_MASTER_ROADMAP.md`).
- Preserve historical roadmaps and reports as historical evidence; do not silently rewrite historical results.
- Distinguish verified, experimental, and planned capabilities. Do not promote research conjectures to established results.

## Navigation and links

- Create navigation README files for major documentation sections.
- Keep documentation understandable without OpenCode (relative links that resolve).
- When moving files, update references in Markdown, notebooks, Python, YAML, JSON, CSV, shell scripts, Dockerfiles, CI workflows, ROS 2 launch files, CMake files, package manifests, agent instructions, and Doxygen configuration.
- Distinguish executable references from historical textual references; preserve historical references where changing them would alter the historical record.

## File preservation

- Preserve existing filenames during the initial migration where possible.
- Preserve original content of historical documents; preserve dates, versions, test results and limitations.
- Add navigation indexes rather than rewriting historical evidence.

## Duplicate documentation

- Classify overlapping documents (AUTHORITATIVE, COMPLEMENTARY, HISTORICAL, SUPERSEDED, EXACT_DUPLICATE, REVIEW_REQUIRED).
- Do not delete documents based only on similar filenames.
- Where appropriate, identify an authoritative document and link complementary/historical documents to it.
