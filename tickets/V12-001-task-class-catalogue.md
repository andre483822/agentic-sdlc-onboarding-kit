# Ticket V12-001 | Task-class catalogue with enforcement

Status: Proposed (not approved for implementation)
Human ticket approval: pending
Feature branch: not created (implementation starts only after human approval and after the v1.1.x manual installation tests are finished)
Authoritative tracker replacement (session only): tickets folder file

Linked planning artefacts:
- Summary design: docs/designs/V12-001-task-class-catalogue-design.md
- High-level plan: not written yet; to be written after the design is reviewed
- Plan review mode: human_review_required

Summary:
Give every adopting project a predefined, expandable catalogue of task classes (the kinds of work agents may carry out once a human has approved a ticket), with clear limits and responsibilities per class, and enforce it so that agents cannot work outside the enabled classes.

Problem / business outcome:
Today `init_project.py` requires `permitted_task_classes` but only prints it in its summary. It is not written to any installed file, and `AGENTS.md` never mentions task classes, so the field neither records nor restricts anything. Teams also get no starting list, and no definition of what each class may or may not touch.

User or technical scenario:
As an engineering lead adopting the kit, I want a short starter list of task classes with clear limits (for example "unit-tests: tests only, no production code"), choose which are enabled for my project, add my own classes later, and have the limits checked automatically, so that agent autonomy stays bounded and auditable.

In scope:
- A catalogue file in the installed project as the single source of truth (class, description, enabled flag, allowed and forbidden paths, extra gates, responsible human).
- A starter list: `unit-tests` and `docs-updates` enabled, `low-risk-bug-fixes` available but disabled.
- `permitted_task_classes` in the initializer config becomes a selection from the catalogue; the result is recorded in `docs/project-context.md`.
- An `AGENTS.md` rule and a skill that make agents classify a ticket before implementation and stop if its class is not enabled.
- A deterministic CI/PR check script comparing changed files with the class's allowed and forbidden paths, using a `task_class` field in the task metrics record.
- Checks in `validate_instructions.py` and `check_project.py` that the catalogue and rule are present and the context is filled in.
- Documentation in the adopter guide ("Choosing your values") and tests for every new behaviour.

Out of scope:
- Making the CI check mandatory on the adopter's platform (a manual branch-protection setting, reported as MANUAL_VERIFICATION).
- Shipping platform-specific hooks as enforced controls (optional examples only, because support varies by tool).
- Semantic enforcement of class limits (the check is path-based and cannot judge intent).
- Any weakening of existing human gates.

Acceptance criteria (draft, for human review):
1. [ ] An installed project contains a task-class catalogue with the starter list and a recorded set of enabled classes in `docs/project-context.md`.
2. [ ] A project team can enable, disable or add a class by editing the catalogue only; no script change is needed.
3. [ ] `AGENTS.md` and the skill instruct agents to classify the ticket and stop when its class is not enabled; `validate_instructions.py` fails if the rule or catalogue is missing.
4. [ ] The CI/PR check fails a change that touches forbidden paths, or paths outside the allowed set, for the ticket's class, and passes a compliant change.
5. [ ] `check_project.py` reports missing catalogue or unresolved class definitions as FAIL and lists the CI-check requirement as MANUAL_VERIFICATION.
6. [ ] Existing governance controls are unchanged: human ticket readiness, branch, plan/design gates, plan deviations, human review/merge, metrics integrity.
7. [ ] All new behaviour has positive and negative automated tests.

Non-functional constraints / security:
- Offline, standard-library only, deterministic output.
- Fail closed: an unknown or disabled class means stop.
- No credential handling or platform changes by the scripts.
- The `AGENTS.md` change is a governance change and needs explicit human approval (`CONTRIBUTING.md`).

Design sources and links:
- docs/designs/V12-001-task-class-catalogue-design.md
- template/AGENTS.md
- template/docs/project-context.md
- template/docs/agent-governance/workflow-map.yaml
- template/docs/agent-metrics/SCHEMA.md
- template/docs/templates/task-metrics.json
- scripts/init_project.py, scripts/check_project.py, scripts/validate_instructions.py, template/scripts/validate_metrics.py

Dependencies and risks:
- Human approval of this ticket, the design and the plan before any implementation.
- Starts only after the v1.1.x manual installation testing has finished and its findings are fixed.
- Risk: path globs differ per project (test folder names), so defaults need per-project tuning.
- Risk: instruction-level controls (`AGENTS.md`, skill) depend on agent compliance; only the CI check or a hook is deterministic.
