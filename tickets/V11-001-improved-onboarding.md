# Ticket V11-001 | v1.1 Improved Onboarding

Status: Done (completed and merged)
Feature branch: version-1-1 (merged to main)
Authoritative tracker replacement (session only): tickets folder file

Linked planning artefacts:
- Summary design: docs/designs/V11-001-improved-onboarding-design.md
- High-level plan: docs/plans/V11-001-improved-onboarding-plan.md
- Plan review mode: human_review_required
- Implementation code edits: completed after in-session human approval

Summary:
Deliver v1.1 onboarding improvements in the existing maintainer repository by adding safe project initialization, readiness checking, instruction consistency validation, and expanded automated tests.

Problem / business outcome:
Teams need a low-friction way to adopt the kit with strong governance controls and clear separation between local static checks and human/platform approvals.

User or technical scenario:
As an engineering lead, I need to initialize and assess an adopting project using deterministic tooling that preserves human readiness, branch, review/merge, scope, and metrics controls.

In scope:
- scripts/init_project.py for safe project initialization (interactive and non-interactive)
- scripts/check_project.py for PASS/FAIL/MANUAL_VERIFICATION readiness reporting
- scripts/validate_instructions.py for deterministic cross-file policy consistency checks
- Expanded tests for initialization, readiness, consistency, metrics, and packaging
- CI workflow updates to fail validation/release paths when checks fail

Out of scope:
- Creating another repository
- Live Jira/GitHub/GitLab connector installation or secrets provisioning
- Automated policy bypasses, self-approval, self-merge, or autonomous production enablement

Acceptance criteria:
1. [x] A project can be initialized from template files with validation, safe path handling, dry-run preview, and no unsafe overwrite behavior.
2. [x] Readiness checker distinguishes local verification from external manual controls using explicit PASS/FAIL/MANUAL_VERIFICATION states.
3. [x] Instruction validator detects contradictory permissions, missing gates/preconditions, missing required references/placeholders, and missing review/metrics links in review templates.
4. [x] Tests cover positive and negative paths for all v1.1 deliverables, including metrics edge cases and deterministic packaging checks.
5. [x] Validation and release workflows run v1.1 checks and do not publish on failures.
6. [x] Existing governance controls remain preserved: human ticket readiness, active branch, plan/design gates, controlled plan deviations, human review/merge, and metrics integrity.

Non-functional constraints / security:
- No credential generation, storage, or connector mutation
- Fail-safe defaults for plan review mode
- Deterministic outputs where applicable

Design sources and links:
- docs/PROJECT_HANDOVER.md
- REPOSITORY_GUIDE.md
- template/AGENTS.md
- template/docs/implementation-planning-policy.md
- template/docs/agent-governance/workflow-map.yaml
- template/docs/agent-metrics/SCHEMA.md
- scripts/build.py
- scripts/validate.py
- template/scripts/validate_metrics.py
- tests/test_release.py

Dependencies and risks:
- Human approval of design/plan before implementation code edits unless explicitly pre-authorized policy applies
- Potential mismatch between packaged template guidance and maintainer docs may require documentation alignment

Assumptions (not approved facts):
- No Jira board is configured for this session; this file is the temporary ticket substitute by human direction
- Branch version-1-1 is the working feature branch for v1.1 work

Unanswered design questions:
1. Should initialization support both YAML and JSON config files, or JSON only in v1.1?
2. Should readiness checker include strict command existence checks or only presence/non-empty command values?
3. Rule severity model for instruction validator: error/warning only, or include info level?

Proposed human effort estimate and assumptions:
- Estimate: 8-14 human-equivalent hours
- Assumptions: no major architectural rework, no external integration blockers, fixture-based tests can be introduced without CI runtime constraints

Human Product/BA readiness approver: Human repository owner (in-session approval)
Ready for Delivery approval evidence: In-session explicit approvals recorded in chat, including plan approval and implementation approval

Agent role and creation timestamp:
- Role: GitHub Copilot (implementation agent)
- Timestamp UTC: 2026-12-09

Final completion comment:
- Human approved plan and implementation progression in-session.
- Delivered scripts:
 - scripts/init_project.py
 - scripts/check_project.py
 - scripts/validate_instructions.py
- Delivered test/workflow/doc updates:
 - tests/test_release.py expanded to 22 passing tests
 - .github/workflows/validate.yml updated to run instruction validation
 - .github/workflows/release.yml updated to run instruction validation
 - scripts/validate.py updated for v1.1 checks
 - Guide split completed: REPOSITORY_GUIDE.md and template/ADOPTION_KIT_GUIDE.md
- Validation evidence (local):
 - python scripts/validate.py: PASS
 - python -m unittest discover -s tests -v: OK (22 tests)
 - python scripts/build.py: PASS, deterministic starter ZIP generated
- Metrics evidence:
 - metrics/V11-001-implementation-metrics.json (validated)
- Merge and push evidence:
 - Feature commit: 0e31425 (v1.1 onboarding tooling, safety checks, and guide split)
 - Merged to main and pushed to origin/main
 - Ticket commit: f102864 (Add local v1.1 ticket artifacts)
