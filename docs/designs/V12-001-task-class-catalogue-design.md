---
ticket: V12-001
title: Task-class catalogue with enforcement
status: draft
human_ticket_approval: pending
branch: not created
plan: not written yet
---
# V12-001 | Summary design

## 1. Objective and scope
- Ticket link: ../../tickets/V12-001-task-class-catalogue.md
- Goal: a predefined, project-expandable catalogue of task classes with clear limits and responsibilities, enforced by layered controls.
- Out of scope: mandatory platform configuration, enforced hooks, semantic enforcement. See the ticket.
- This design is a proposal. Nothing is implemented. Implementation starts only after human approval and after the v1.1.x manual installation tests are finished.

## 2. Current state (verified in the repository)
- `scripts/init_project.py` requires `permitted_task_classes` and validates it as a non-empty list, but writes it only into the printed or JSON summary. No installed file records it.
- `template/AGENTS.md` does not mention task classes, so agents are not told to stay inside any class.
- `pre_authorised_categories` is a different, optional field. It is recorded in `docs/implementation-planning-policy.md` only for `pre_authorised_execution` and waives only the separate plan review. It does not grant permission to do work. It must stay separate from task classes.

## 3. Proposed design
Layered controls, all reading one catalogue.

1. **Catalogue (single source of truth):** `docs/agent-governance/task-classes.yaml` in the installed project. Per class:
   - `name`, `description`, `enabled`
   - `allowed_paths` and `forbidden_paths` (glob patterns)
   - `extra_gates` (for example "failing test first" for bug fixes)
   - `responsible_human` (who approves tickets of this class)
2. **Starter list:**
   - `unit-tests` (enabled): tests only, no production code.
   - `docs-updates` (enabled): documentation only, excluding `AGENTS.md`, governance and policy files.
   - `low-risk-bug-fixes` (available, disabled): requires a failing test first; production code limited to the allowed paths.
   Project teams enable, disable or add classes by editing this file only.
3. **Initializer:** `permitted_task_classes` becomes a selection from the catalogue (default: the enabled starter classes). `init_project.py` writes the catalogue and a line `- Permitted task classes: ...` into `docs/project-context.md`. Class definitions that need human tuning are marked `TODO` and flagged by `check_project.py` until resolved.
4. **Instruction control:** a new rule in `AGENTS.md` and a skill `.agents/skills/task-class-check`: classify the ticket against the catalogue before implementation; if the class is missing or disabled, STOP and escalate. The metrics record gets a new `task_class` field.
5. **Deterministic control:** a script (working name `check_task_class.py`) for CI and PR checks. It reads `task_class` from the metrics record and compares `git diff --name-only <base>...HEAD` with the class's allowed and forbidden paths. It fails on any violation. It is binding only when the adopter marks it as a required status check (manual platform setting, reported as MANUAL_VERIFICATION).
6. **Validators:** `validate_instructions.py` fails if the catalogue or the `AGENTS.md` rule is missing or inconsistent. `check_project.py` reports the catalogue, the recorded classes and unresolved definitions.
7. **Optional hooks:** documented examples only, because hook support varies by tool.
8. **Documentation:** the adopter guide gains a "Choosing your values" section covering every config value, including task classes and how to extend the catalogue.

## 4. Strength of each control (stated plainly)
| Control | Strength |
|---|---|
| `AGENTS.md` rule, skill | Instruction-level. Followed by agents, not enforced by a machine. |
| CI/PR check script | Deterministic, but binding only if made a required check. |
| Hook | Deterministic, but platform-specific and optional. |
| Validators | Prove the catalogue and rule exist, not that agents obey them. |

## 5. Caveats and risks
- Path checks approximate class limits. They cannot tell a harmless wording fix from a policy change, so "docs only" is a boundary on files, not on meaning.
- Default paths such as `tests/**` do not fit every project; defaults need per-project tuning.
- The `AGENTS.md` change is a governance change and needs explicit human approval. It tightens control and must never weaken a gate.
- Adding a required field to the metrics schema affects existing records and `validate_metrics.py`. Existing records need a documented migration or a tolerant default.
- Config compatibility: today `permitted_task_classes` takes free text. Selecting from a catalogue is a behaviour change that needs a clear error for unknown names and a note in the changelog.

## 6. Test strategy (draft)
- Initializer: catalogue written, classes recorded, unknown class rejected, dry-run unchanged.
- Validators: missing catalogue or rule fails; filled-in installation passes.
- CI check: allowed paths pass; forbidden or out-of-scope paths fail; disabled or unknown class fails; missing `task_class` fails.
- Packaging: new files appear in the starter ZIP.
- Metrics: new field accepted and required per the migration decision.

## 7. Open decisions for the human reviewer
1. Approve the proposed starter classes and their limits.
2. Approve the `AGENTS.md` rule (governance change).
3. Choose a metrics migration approach for existing records.
4. Choose the release: a minor version (v1.2.0) is suggested because behaviour and schema change.
5. Confirm that class definitions remain human-written text with `TODO` markers rather than generated.

## 8. Sequencing
1. Finish the v1.1.x manual installation test and fix its findings (v1.1.9).
2. Human review of this design, then a high-level plan (`docs/plans/V12-001-...-plan.md`).
3. Implementation on a feature branch after approval.
