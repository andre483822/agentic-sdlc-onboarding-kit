# Changelog

## 1.1.3
- Fixed starter ZIP packaging to include adopter tooling scripts under `scripts/`, including `init_project.py`, `check_project.py`, and `validate_instructions.py`.
- Updated packaging tests to assert required adopter scripts are present in release artifacts.
- Clarified maintainer release guidance to reflect template content plus adopter tooling scripts in distribution archives.

## 1.1.2
- Added local tickets tracker support (`tickets`) across project initialization, readiness checks, and governance workflow mapping.
- Improved instruction validation messaging by classifying expected template placeholders as onboarding notes in non-strict mode.
- Extended adopter and governance documentation to cover local ticket-file workflows when Jira/GitHub Issues are not approved or available.
- Expanded automated test coverage for tickets tracker variants, local tickets folder bootstrapping, and related validation paths.
- Added maintainer guidance for tracker selection and local ticket filename conventions under `tickets/`.

## 1.1.0
- Added onboarding tooling scripts for project initialization, readiness assessment, and instruction consistency validation.
- Implemented safe existing-repository adoption behavior in initializer: merge-by-default, dry-run conflict reporting, and explicit confirmation requirement for destructive overwrite mode.
- Expanded automated test coverage across initialization, readiness PASS/FAIL/MANUAL_VERIFICATION states, instruction consistency checks, metrics validation edge cases, packaging determinism, and workflow guardrails.
- Updated validation and release workflows to run instruction consistency checks before build and publication.
- Extended maintainer validation to include v1.1 tooling checks and instruction validation.
- Split guide documentation by audience and scope:
	- Maintainer guide in REPOSITORY_GUIDE.md.
	- Adopter guide in template/ADOPTION_KIT_GUIDE.md.
- Added explicit release and distribution documentation for version bump, tag push, release workflow trigger, and GitHub asset download path.
- Added project handover, ticket-linked design and implementation plan artefacts for V11-001.
- Added and validated implementation metrics record for V11-001 in metrics/V11-001-implementation-metrics.json.

## 1.0.0
- Consolidated Team Leader Quick Start, Technical Implementation Guide and repository starter templates.
- Added ticket/branch gates, agent-led refinement with human approval, design and plan controls, scope-change governance, metrics and reusable learning.
- Added validation, deterministic distribution ZIP build and GitHub release workflows.
