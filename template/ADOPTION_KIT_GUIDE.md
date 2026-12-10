# Agentic SDLC | Unified Repository Starter Kit (v1.0)

This folder is the implementation asset set intended to be merged into an adopting repository. If you also have the maintainer repository docs, read them first; otherwise begin with `docs/onboarding/01-prerequisites.md` and the remaining onboarding steps in order.

## Audience and scope
This guide is for adopting engineering teams integrating the starter kit into an application repository.

For maintainer and release operations on the source repository, use `REPOSITORY_GUIDE.md` at repository root.

## Getting the starter kit
Download the starter kit from the repository GitHub Releases page.
1. Select the required release tag (for example `v1.1.0`).
2. Download `agentic-sdlc-starter-vX.Y.Z.zip` and its `.sha256` checksum.
3. Verify checksum integrity before merging kit files into your project repository.

## Ten-step adoption path
1. **Approve scope:** Confirm service, approved AI tool/model, data boundary, team owner and permitted autonomy. (`docs/onboarding/01-prerequisites.md`)
2. **Install and configure:** Copy this starter kit content into the project root, review existing controls and complete TODO fields. (`docs/onboarding/02-configuration.md`)
3. **Connect tools:** Choose Jira OR GitHub Issues OR local `tickets/` files as authoritative ticket source; GitHub OR GitLab as code host. Configure approved identity, connectors, audit and workflow. (`docs/onboarding/03-connectors.md`)
4. **Set human gates:** BA/lead agent may draft/refine tickets, but human alone approves Ready for Delivery. Set branch protection and PR/MR review. (`docs/agent-governance/`)
5. **Verify ticket and branch:** No implementation without approved ticket and active isolated branch. (`AGENTS.md`)
6. **Design and plan:** Create ticket-named summary design and high-level plan in repository. Apply human plan review by default; pre-authorised execution only where explicitly approved. (`docs/implementation-planning-policy.md`)
7. **Implement:** Follow approved scope and plan. No silent replanning; escalate material deviations. (`.agents/roles/developer.md`)
8. **Test and hand off:** Run approved checks, create draft PR/MR, hand off to In Review/Test. Human controls merge/Done. (`.github/` or `.gitlab/`)
9. **Capture evidence:** Maintain `docs/agent-metrics/<TICKET-ID>.json` and validate it. (`scripts/validate_metrics.py`)
10. **Learn and scale:** Curate lessons into reviewed instructions/skills; measure value and decide whether to expand. (`docs/agent-learning.md`)

## Configuration essentials
- `AGENTS.md` is the **canonical policy**. Other prompts must defer to it.
- `.agents/roles/` are portable role prompts, **not automatically registered agents**.
- `.agents/skills/` contains reusable skill content; verify support in the chosen agent platform.
- `docs/agent-governance/workflow-map.yaml` is a logical example, not a live Jira configuration.
- `docs/plans/` and `docs/designs/` hold ticket-named files. Use `docs/templates/implementation-*.md`.
- `docs/templates/task-metrics.json` is the single schema baseline; validate with the script.
- Platform approvals, connectors, identity and branch protections require configuration outside this repository.

## Human gates cannot be bypassed
Human-approved Ready for Delivery ticket -> active task branch -> committed design + plan -> human plan review **or explicit human pre-authorisation** -> implementation -> In Review/Test -> human PR/MR approval and merge -> human Done. Any material change returns to human decision.

## First safe exercise
1. BA agent drafts a sample issue in a test project; confirm it cannot self-approve.
2. Human approves a bounded unit-test ticket.
3. Developer agent verifies branch, creates design and plan, and waits for human plan review by default.
4. After approval, agent implements, tests, records metrics and opens draft PR/MR.
5. Human reviews and closes; learning curator proposes one reusable lesson.
6. Run `docs/onboarding/04-smoke-test.md` and record sign-off.

## Command catalog for adopting teams
1. `python scripts/init_project.py ...`
Purpose: initialize or merge kit files into a target repository with dry-run preview, conflict reporting, and safe merge defaults.

2. `python scripts/check_project.py --project-dir <path> --output <text|json>`
Purpose: produce PASS, FAIL, and MANUAL_VERIFICATION readiness evidence.

3. `python scripts/validate_instructions.py --project-dir <path> --output <text|json>`
Purpose: run deterministic cross-file governance consistency checks.

4. `python scripts/validate_metrics.py <record.json>`
Purpose: validate ticket metrics records for structural and governance-related requirements.

## Usage

### Initializer options
Run `python scripts/init_project.py --help` for the options and valid choices. Required values can be supplied as flags, in a JSON `--config` object, or through `--interactive`. For config keys use option names with underscores (for example `project_name`); hyphens are also accepted. Explicit command-line values override config values. `--config`, `--interactive`, `--dry-run`, and `--output` are command-line controls, not config keys.

| Option | Accepted value |
| --- | --- |
| `--target-dir` | Required directory path outside the kit; an existing directory or a new directory with an existing parent. Root and home are not allowed. |
| `--project-name` | Required non-empty project name. |
| `--tracker` | Required: `jira`, `github`, or `tickets`. |
| `--code-host` | Required: `github` or `gitlab`. |
| `--repository-url` | Required HTTP, HTTPS, or SSH URL, or `git@host:path`. |
| `--protected-branch` | Required non-empty base branch name, such as `main`. |
| `--approved-tool-model` | Required non-empty tool/model name approved by your organisation; not a fixed list. |
| `--data-classification` | Required non-empty classification used by your organisation; not a fixed list. |
| `--build-command`, `--test-command` | Required non-empty commands, quoted when they contain spaces. They are recorded, not run. |
| `--lint-command`, `--security-command` | Non-empty commands; each defaults to `not_configured`. They are recorded, not run. |
| `--plan-path`, `--design-path` | Non-empty folder paths; default to `docs/plans/` and `docs/designs/`. |
| `--human-ready-approver`, `--human-reviewer`, `--security-contact` | Required non-empty human approver, reviewer, and contact values. |
| `--permitted-task-classes` | Required non-empty comma-separated list of task classes approved for your project; no fixed list. |
| `--plan-review-mode` | `human_review_required` (default) or `pre_authorised_execution`. |
| `--plan-authoriser`, `--plan-authorisation-evidence`, `--pre-authorised-categories` | Required for `pre_authorised_execution`: a named human, approval evidence, and a non-empty comma-separated list of approved categories. |
| `--existing-repo-mode` | `merge` (default, preserves conflicts) or `overwrite` (replaces conflicts). |
| `--confirm-overwrite-existing` | Required for overwrite: exactly `OVERWRITE_EXISTING_FILES`. |
| `--config` | Path to a JSON object; list options accept either a comma-separated string or an array of non-empty strings. |
| `--interactive` | Flag: prompt for missing required inputs. |
| `--dry-run` | Flag: preview without writing. |
| `--output` | `text` (default) or `json`. Errors may be printed as text even with JSON output. |

Use your own approved values rather than copying the examples verbatim. Initialisation records the provided settings; it does not verify external approvals or configure platform controls.

### Use Case 1: New project initialization
You are onboarding a brand-new project directory and want fully rendered starter files.
Problem statement: "I need to create a fresh project baseline from the kit with explicit governance and command configuration values."

1. Preview:
```bash
python scripts/init_project.py --target-dir /tmp/new-project --project-name "Example Service" --tracker jira --code-host github --repository-url https://github.com/example/service --protected-branch main --approved-tool-model "approved-model" --data-classification "official-sensitive" --build-command "make build" --test-command "make test" --human-ready-approver "PO" --human-reviewer "Lead Engineer" --security-contact "Security Lead" --permitted-task-classes "unit-tests,docs-updates" --dry-run --output json
```
Expected end-result: DRY_RUN with mostly create operations and zero destructive operations.

2. Apply:
```bash
python scripts/init_project.py --target-dir /tmp/new-project --project-name "Example Service" --tracker jira --code-host github --repository-url https://github.com/example/service --protected-branch main --approved-tool-model "approved-model" --data-classification "official-sensitive" --build-command "make build" --test-command "make test" --human-ready-approver "PO" --human-reviewer "Lead Engineer" --security-contact "Security Lead" --permitted-task-classes "unit-tests,docs-updates" --output json
```
Expected end-result: CREATED summary and generated project files configured with provided values.

### Use Case 2: Existing repository adoption in safe merge mode
You are adopting the kit into a repository that already contains instructions, CI, and project files.
Problem statement: "I need to add kit files without unexpectedly overwriting existing project content."

1. Preview merge into existing repo:
```bash
python scripts/init_project.py --target-dir /path/to/existing-repo --project-name "Example Service" --tracker jira --code-host github --repository-url https://github.com/example/service --protected-branch main --approved-tool-model "approved-model" --data-classification "official-sensitive" --build-command "make build" --test-command "make test" --human-ready-approver "PO" --human-reviewer "Lead Engineer" --security-contact "Security Lead" --permitted-task-classes "unit-tests,docs-updates" --dry-run --output json
```
Expected end-result: conflict list identifies files already present; no files are changed.

2. Apply safe merge:
```bash
python scripts/init_project.py --target-dir /path/to/existing-repo --project-name "Example Service" --tracker jira --code-host github --repository-url https://github.com/example/service --protected-branch main --approved-tool-model "approved-model" --data-classification "official-sensitive" --build-command "make build" --test-command "make test" --human-ready-approver "PO" --human-reviewer "Lead Engineer" --security-contact "Security Lead" --permitted-task-classes "unit-tests,docs-updates" --output json
```
Expected end-result: new files are created, conflicting files are preserved, and summary reports skip_conflict entries.

### Use Case 3: Controlled overwrite mode for existing repositories
You have explicit human approval to replace conflicting files in an existing repository.
Problem statement: "I need to intentionally overwrite known conflicts and require an explicit destructive-action confirmation."

1. Run only if explicitly approved:
```bash
python scripts/init_project.py --target-dir /path/to/existing-repo --project-name "Example Service" --tracker jira --code-host github --repository-url https://github.com/example/service --protected-branch main --approved-tool-model "approved-model" --data-classification "official-sensitive" --build-command "make build" --test-command "make test" --human-ready-approver "PO" --human-reviewer "Lead Engineer" --security-contact "Security Lead" --permitted-task-classes "unit-tests,docs-updates" --existing-repo-mode overwrite --confirm-overwrite-existing OVERWRITE_EXISTING_FILES --output json
```
Expected end-result: conflicting files are overwritten and summary reports overwrite entries.

### Use Case 4: Post-initialization readiness and consistency checks
You initialized or merged the kit and now need operational confidence before agent-driven delivery starts.
Problem statement: "I need a local readiness verdict plus deterministic instruction consistency checks before moving to ticket execution."

1. Run readiness report:
```bash
python scripts/check_project.py --project-dir /path/to/target-repo --output json
```
Expected end-result: clear local PASS/FAIL plus explicit MANUAL_VERIFICATION items for platform controls.

2. Run instruction consistency check:
```bash
python scripts/validate_instructions.py --project-dir /path/to/target-repo --output json
```
Expected end-result: PASS when invariant rules hold; otherwise actionable findings by file and rule.

### Use Case 5: Validate task metrics records
You completed a ticket and need to confirm metrics evidence is valid before PR/MR handoff.
Problem statement: "I need a deterministic validation of the task metrics JSON record."

1. Run:
```bash
python scripts/validate_metrics.py docs/agent-metrics/<TICKET-ID>.json
```
Expected end-result: PASS for valid record, or explicit field-level errors that must be corrected.

## Recommended sequence for adopting teams
1. Acquire tagged starter ZIP artifact.
2. Run Session 2 dry-run against target repository.
3. Review conflicts and choose merge or approved overwrite path.
4. Apply initialization.
5. Run readiness and instruction checks.
6. Complete manual approvals and smoke tests.
7. Start bounded ticket workflow with human readiness and review gates.

**Not blanket Home Office authorisation.** Confirm service-specific policies and platform entitlements. Do not copy synthetic examples into production as measured evidence.
