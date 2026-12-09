---
ticket: V11-001
title: v1.1 improved onboarding
status: draft
branch: version-1-1
design: ../designs/V11-001-improved-onboarding-design.md
review_mode: human_review_required
---
# V11-001 | High-level implementation plan

## 1. Objective and boundaries
- Approved ticket and acceptance criteria: tickets/V11-001-improved-onboarding.md
- In scope:
  - Implement scripts/init_project.py, scripts/check_project.py, and scripts/validate_instructions.py.
  - Add fixture-backed test coverage for initialization, readiness states, instruction consistency, metrics cases, and packaging checks.
  - Integrate expanded checks into GitHub validation and release workflows.
  - Align inconsistent wording in onboarding docs where it conflicts with current distribution behavior.
- Out of scope:
  - Creating a second repository.
  - Platform connector setup, secret provisioning, or permission mutation.
  - Governance control bypasses.
- Human ticket readiness approval: pending in local ticket file.

## 2. Ordered implementation steps
| # | Step | Expected files or components | Acceptance criterion | Validation |
|---|---|---|---|---|
| 1 | Add initializer CLI with safe defaults and dry-run preview | scripts/init_project.py | Supports required input fields, safe path checks, and dry-run mode without writes | Unit tests for valid and invalid flows |
| 2 | Add readiness checker with tri-state reporting | scripts/check_project.py | Emits PASS, FAIL, MANUAL_VERIFICATION with explicit evidence | Unit tests with fixture projects |
| 3 | Add deterministic instruction consistency validator | scripts/validate_instructions.py | Detects contradictions, missing references, placeholder leaks, and missing governance links | Unit tests with intentional broken fixtures |
| 4 | Expand metrics and packaging tests | tests/ plus fixtures | Covers positive and negative metrics and deterministic packaging assertions | unittest suite passes locally |
| 5 | Integrate scripts into CI workflows | .github/workflows/validate.yml and .github/workflows/release.yml | Any failed check blocks validate or release path | Workflow logic validated by static review and local test commands |
| 6 | Align docs with current distribution reality | relevant docs under template/docs and template/ADOPTION_KIT_GUIDE.md if needed | Guidance matches template-only ZIP behavior and current commands | Validation/tests still pass and doc references resolve |

## 3. Estimate and metrics baseline
- Estimated equivalent human effort: 8 to 14 hours.
- Estimate assumptions:
  - No major re-architecture required.
  - CLI and validators can remain stdlib-only.
  - Fixture setup remains moderate in scope.
- Metrics artefact: docs/agent-metrics/V11-001.json (to be created when implementation starts).

## 4. Dependencies, risks and stop conditions
- Dependencies:
  - Human confirmation of ticket readiness and plan approval for implementation start.
  - Agreement on initializer config format and validator severity model.
- Risks:
  - Overly strict keyword rules causing false positives.
  - Documentation and policy text drift across multiple files.
  - Test fixtures becoming too coupled to wording instead of invariant behavior.
- Conditions requiring human reapproval:
  - Changes to governance gate semantics.
  - Introduction of non-stdlib dependencies.
  - Scope expansion beyond v1.1 deliverables.

## 5. Review gate
- Mode: human_review_required.
- Policy authorisation link for pre-authorised mode: not applicable.
- Human reviewer and decision date: pending.
- Implementation start permitted: NO until human plan approval is recorded.

## 6. Execution log and controlled changes
| Date UTC | Step | Outcome | Minor note or material deviation | Human decision link |
|---|---|---|---|---|
| 2026-12-09 | Planning only | Created ticket-linked design and plan artefacts | No implementation code changes made | Pending |

## 7. Handoff
- Planned versus implemented: planning complete; implementation not started.
- Approved deviations: none.
- Tests and CI: baseline existing suite previously re-run successfully; no new tests added yet.
- PR or MR: not opened.
- Human reviewer: pending.
