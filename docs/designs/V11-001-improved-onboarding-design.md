---
ticket: V11-001
title: v1.1 improved onboarding
status: draft
human_ticket_approval: pending
branch: version-1-1
plan: ../plans/V11-001-improved-onboarding-plan.md
---
# V11-001 | Summary design

## 1. Objective and approved scope
- Ticket link: ../../tickets/V11-001-improved-onboarding.md
- Acceptance criteria covered:
  - Add safe project initialization capability in maintainers scripts.
  - Add local readiness verification with explicit PASS, FAIL, and MANUAL_VERIFICATION outcomes.
  - Add deterministic instruction consistency validation across governance artefacts.
  - Expand automated test coverage for initialization, readiness, instruction consistency, metrics edge cases, and packaging checks.
  - Integrate expanded checks into validation and release workflows without allowing publish on failure.
- Explicitly out of scope:
  - Creating another repository.
  - Provisioning connectors, credentials, permissions, or branch protection automatically.
  - Bypassing human readiness, review, merge, or done gates.

## 2. Current context
- Existing baseline scripts:
  - scripts/validate.py validates required files, JSON parseability, selected policy markers, and metrics sample execution.
  - scripts/build.py performs deterministic template-only packaging and checksum generation.
  - template/scripts/validate_metrics.py validates task metrics records with structural and policy-related checks.
- Existing tests:
  - tests/test_release.py currently checks build success and a small set of policy markers.
- Existing workflows:
  - .github/workflows/validate.yml runs repository validation and unit tests.
  - .github/workflows/release.yml verifies tag and version alignment, reruns validation/tests, builds, then publishes release assets.

## 3. Proposed high-level design
- Components and interfaces touched:
  - New script: scripts/init_project.py
  - New script: scripts/check_project.py
  - New script: scripts/validate_instructions.py
  - New and expanded tests under tests/
  - Workflow updates under .github/workflows/
  - Documentation alignment updates where wording conflicts with template-only ZIP behavior
- Data flow and behavior model:
  - Initialization
    - Input: CLI flags and optional config file.
    - Validation: required values, allowable enumerations, safe path checks, overwrite prevention.
    - Rendering: copy from template/ into target path; apply deterministic placeholder replacement for known fields.
    - Output: dry-run preview or write operations plus machine-readable summary including outstanding human manual approvals.
  - Readiness checker
    - Input: project path and optional output format.
    - Evaluation:
      - PASS for local verifiable controls.
      - FAIL for missing or invalid local artefacts.
      - MANUAL_VERIFICATION for external platform or governance controls not verifiable from files.
    - Output: human-readable report and JSON report.
  - Instruction validator
    - Input: repository root path.
    - Rule engine: deterministic invariants with rule IDs, severity, file path, and remediation guidance.
    - Scope: AGENTS policy, Copilot instructions, role prompts, planning policy, workflow map, review templates, metrics schema/template references, and mandatory gate language.
- Security, privacy, and operations considerations:
  - No credential handling, no external API actions, no platform mutation.
  - Fail-closed defaults for planning mode and governance constraints.
  - Reproducible outputs where feasible for CI stability.
- Alternatives considered:
  - Alternative: only extend scripts/validate.py for all v1.1 checks.
  - Decision: keep separate focused scripts for initialization, readiness, and policy consistency to improve maintainability, test granularity, and operator usability.

## 4. Assumptions and unresolved questions
| Question or assumption | Source | Impact | Human decision required? | Status |
|---|---|---|---|---|
| Jira board is not configured for this branch session; local ticket files substitute tracker interaction | Human instruction in chat | Low, local process only | No | Accepted for this session |
| Pre-authorised execution categories are not defined in repository defaults | implementation-planning-policy.md | Medium, affects initialization defaults | Yes | Open |
| Instruction validator severity taxonomy should be error and warning only | Design choice | Medium, affects CI behavior | Yes | Open |
| Config file format for initializer should be JSON first, with optional YAML deferred | Simplicity and stdlib constraint | Medium | Yes | Open |

## 5. Validation and traceability
| Acceptance criterion | Design element | Proposed test |
|---|---|---|
| Safe initialization with dry-run and overwrite prevention | init_project path and write-control logic | Unit tests for dry-run, existing directory conflict, unsafe path rejection |
| Readiness tri-state outputs | check_project rule classification and reporter | Fixtures producing PASS, FAIL, and MANUAL_VERIFICATION |
| Deterministic instruction consistency checks | validate_instructions invariant rules | Contradictory fixture files and broken reference fixtures |
| Expanded metrics edge-case coverage | tests targeting template/scripts/validate_metrics.py expectations | Positive and negative metrics JSON fixtures |
| Packaging determinism and alignment | existing build plus expanded tests | Repeat-build checksum stability and version-tag logic checks |

## 6. Review and decisions
- Review mode and evidence: human_review_required by default.
- Human reviewer: pending.
- Decision and date: pending.
- Approved deviations: none at draft time.
