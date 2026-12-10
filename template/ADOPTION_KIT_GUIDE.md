# Agentic SDLC | Unified Repository Starter Kit

This guide is for adopting engineering teams installing the starter kit into an application repository. Everything you need is in the downloaded kit ZIP. For maintainer and release operations on the source repository, see `REPOSITORY_GUIDE.md` in the source repository (it is not part of the ZIP).

Note: `init_project.py` copies this guide into your repository. In your repository, only `scripts/validate_metrics.py` exists. `init_project.py`, `check_project.py` and `validate_instructions.py` stay in the extracted kit folder, so run them from there (see "Where each script lives and runs").

## Prerequisites
- Python 3 (the kit is tested with Python 3.12). No third-party packages are needed.
- Git, and an existing target directory or a new directory whose parent exists.
- The values you will record: project name, tracker, code host, repository URL, protected branch, approved tool/model, data classification, build/test commands, and named human approver, reviewer and security contact.

## Getting the starter kit
Download the starter kit from the repository GitHub Releases page.
1. Select the required release tag (for example `v1.1.0`).
2. Download `agentic-sdlc-starter-vX.Y.Z.zip` and `agentic-sdlc-starter-vX.Y.Z.zip.sha256` into the same folder. Use the browser on the Releases page, or the command line (replace `<releases-url>` with the release's download URL shown on the Releases page):
```bash
curl -L -O "<releases-url>/agentic-sdlc-starter-vX.Y.Z.zip" -O "<releases-url>/agentic-sdlc-starter-vX.Y.Z.zip.sha256"
```
```powershell
curl.exe -L -O "<releases-url>/agentic-sdlc-starter-vX.Y.Z.zip" -O "<releases-url>/agentic-sdlc-starter-vX.Y.Z.zip.sha256"
```
3. Verify the checksum. The `.sha256` file contains the expected hash; the two values must match.
```bash
# Linux / macOS / Git Bash
sha256sum -c agentic-sdlc-starter-vX.Y.Z.zip.sha256
```
```powershell
# Windows PowerShell: prints True when the checksum matches, False when it does not
(Get-FileHash .\agentic-sdlc-starter-vX.Y.Z.zip -Algorithm SHA256).Hash.ToLower() -eq ((Get-Content .\agentic-sdlc-starter-vX.Y.Z.zip.sha256) -split '\s+')[0]
```
Expected end-result: `sha256sum` prints `OK`, or PowerShell prints `True`. Do not continue otherwise; download the files again.
4. Extract the ZIP into a working folder, for example `agentic-sdlc-kit`. This folder is "the kit folder" in the rest of this guide.
```bash
unzip agentic-sdlc-starter-vX.Y.Z.zip -d agentic-sdlc-kit
```
```powershell
Expand-Archive .\agentic-sdlc-starter-vX.Y.Z.zip -DestinationPath .\agentic-sdlc-kit
```

Do not copy the kit folder into your repository by hand. The ZIP contains the template files twice (at its root and under `template/`) plus the kit's own tooling, so a manual copy puts duplicates and tooling into your project. Always install with `init_project.py`, which copies only the `template/` content into your repository.

## Quick start
Run all commands from the kit folder. Replace `<target-dir>` with your repository folder, or a new folder whose parent exists (for example `/tmp/new-project` on Linux/macOS or `$env:TEMP\new-project` in Windows PowerShell). Replace each `<...>` placeholder including the angle brackets, and put paths that contain spaces in double quotes.

1. Create `kit-config.json` in the kit folder with your own approved values. Use underscores in key names.
```json
{
  "project_name": "Example Service",
  "tracker": "jira",
  "code_host": "github",
  "repository_url": "https://github.com/example/service",
  "protected_branch": "main",
  "approved_tool_model": "approved-model",
  "data_classification": "official-sensitive",
  "build_command": "make build",
  "test_command": "make test",
  "human_ready_approver": "PO",
  "human_reviewer": "Lead Engineer",
  "security_contact": "Security Lead",
  "permitted_task_classes": ["unit-tests", "docs-updates"]
}
```
Do not copy the example values verbatim; they are placeholders. Save the file as UTF-8 text (with or without a BOM, so Notepad and PowerShell both work).

2. Preview (no files are written):
```bash
python scripts/init_project.py --config kit-config.json --target-dir <target-dir> --dry-run
```
Expected end-result: a header naming the script, progress lines `[1/4]` to `[4/4]`, and `RESULT: PASS - dry run complete, no files were written.` The file operations show `create` entries and no `overwrite` entries.

3. Apply:
```bash
python scripts/init_project.py --config kit-config.json --target-dir <target-dir>
```
Expected end-result: `RESULT: PASS - N file(s) written to <target-dir>` (status `CREATED`), followed by the exact commands for the next step.

4. Check readiness and instruction consistency:
```bash
python scripts/check_project.py --project-dir <target-dir>
python scripts/validate_instructions.py --project-dir <target-dir>
```
Expected end-result: both end with `RESULT: PASS`. The readiness report also lists MANUAL VERIFICATION items you must confirm on your platform. "Reading the output" below explains what to do about FAIL.

5. Continue with the onboarding path below, starting at `docs/onboarding/01-prerequisites.md` in your repository.

## Reading the output
Every script prints a header with its name and the kit version, numbered progress lines while it works, and a final `RESULT:` line.
| Result line | Meaning | What to do |
| --- | --- | --- |
| `RESULT: PASS` | The step completed. | Follow the "Next steps" printed below it. |
| `RESULT: PASS WITH ACTION NEEDED` | `init_project.py` finished but kept existing files that conflict with the kit. | Merge the kit content into the listed files by hand (see Use Case 2). |
| `RESULT: FAIL` | Nothing is broken silently; the problems are listed above the result. | Fix each listed item and run the same command again. |

Exit codes: `0` success, `1` the checks found problems or a step failed, `2` the command could not run (for example a wrong path or an invalid option). `check_project.py` hides passing checks by default; add `--verbose` to list them. For tools and pipelines add `--output json`, which prints only JSON and no header or progress lines.

## Where each script lives and runs
| Script | Lives in | Run from |
| --- | --- | --- |
| `scripts/init_project.py` | the kit folder | the kit folder |
| `scripts/check_project.py` | the kit folder | the kit folder, with `--project-dir <your repository>` |
| `scripts/validate_instructions.py` | the kit folder | the kit folder, with `--project-dir <your repository>` |
| `scripts/validate_metrics.py` | your repository (copied by `init_project.py`) | your repository root |

## Ten-step adoption path
1. **Approve scope:** Confirm service, approved AI tool/model, data boundary, team owner and permitted autonomy. (`docs/onboarding/01-prerequisites.md`)
2. **Install and configure:** Install the kit with `init_project.py` (see Quick start), review existing controls and complete TODO fields. (`docs/onboarding/02-configuration.md`)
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
Run each command from the location shown in "Where each script lives and runs".

1. `python scripts/init_project.py --config <config.json> --target-dir <path> [--dry-run] [--output <text|json>]`
Purpose: initialize or merge kit files into a target repository with dry-run preview, conflict reporting, and safe merge defaults. All options are in the table below; `--help` lists them too.

2. `python scripts/check_project.py --project-dir <path> --output <text|json>`
Purpose: produce PASS, FAIL, and MANUAL_VERIFICATION readiness evidence. Exit code 0 means no FAIL result; exit code 1 means at least one FAIL.

3. `python scripts/validate_instructions.py --project-dir <path> --output <text|json>`
Purpose: run deterministic cross-file governance consistency checks. Exit code 1 means at least one error.

4. `python scripts/validate_metrics.py <record.json>`
Purpose: validate ticket metrics records for structural and governance-related requirements.

## Usage

### Initializer options
Run `python scripts/init_project.py --help` for the options and valid choices. Required values can be supplied as flags, in a JSON `--config` object (see the Quick start example), or through `--interactive`. For config keys use option names with underscores (for example `project_name`); hyphens are also accepted. Explicit command-line values override config values. `--config`, `--interactive`, `--dry-run`, and `--output` are command-line controls, not config keys.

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

The use cases below assume `kit-config.json` from the Quick start and are run from the kit folder. Add any flag from the table to override a config value.

### Use Case 1: New project initialization
You are onboarding a brand-new project directory and want fully rendered starter files.
Problem statement: "I need to create a fresh project baseline from the kit with explicit governance and command configuration values."

1. Preview:
```bash
python scripts/init_project.py --config kit-config.json --target-dir <new-project-dir> --dry-run
```
Expected end-result: `RESULT: PASS`, with mostly create operations and zero destructive operations.

2. Apply:
```bash
python scripts/init_project.py --config kit-config.json --target-dir <new-project-dir>
```
Expected end-result: `RESULT: PASS`, status CREATED, and generated project files configured with provided values.

### Use Case 2: Existing repository adoption in safe merge mode
You are adopting the kit into a repository that already contains instructions, CI, and project files.
Problem statement: "I need to add kit files without unexpectedly overwriting existing project content."

1. Create a branch in the existing repository first (for example `git switch -c adopt-agentic-kit`) so the merge can be reviewed or reverted with git.

2. Preview merge into existing repo:
```bash
python scripts/init_project.py --config kit-config.json --target-dir <existing-repo-dir> --dry-run
```
Expected end-result: a `Conflicts:` list names the files already present (they would be kept unchanged); no files are changed.

3. Apply safe merge:
```bash
python scripts/init_project.py --config kit-config.json --target-dir <existing-repo-dir>
```
Expected end-result: new files are created, conflicting files are preserved, and the result reads `PASS WITH ACTION NEEDED` while conflicts remain.

4. Resolve each conflicting file by hand. The kit's version of every file is in the `template/` folder of the kit. `AGENTS.md` and the PR/MR template must keep the kit's gate rules, so copy the missing wording from `template/AGENTS.md` and `template/.github/pull_request_template.md` (or the `.gitlab` equivalent) into your files, then run the Use Case 4 checks.

### Use Case 3: Controlled overwrite mode for existing repositories
You have explicit human approval to replace conflicting files in an existing repository.
Problem statement: "I need to intentionally overwrite known conflicts and require an explicit destructive-action confirmation."

1. Make sure the target repository has no uncommitted work (`git status` is clean) so the overwrite can be reviewed or reverted with git.
2. Preview the overwrite and review the conflict list (no files are changed):
```bash
python scripts/init_project.py --config kit-config.json --target-dir <existing-repo-dir> --existing-repo-mode overwrite --confirm-overwrite-existing OVERWRITE_EXISTING_FILES --dry-run
```
Expected end-result: an `Existing files that would be overwritten:` list naming each file (in JSON output, the `overwritten` array); no files are changed.

3. Run only if explicitly approved:
```bash
python scripts/init_project.py --config kit-config.json --target-dir <existing-repo-dir> --existing-repo-mode overwrite --confirm-overwrite-existing OVERWRITE_EXISTING_FILES
```
Expected end-result: the listed files are overwritten and the summary reports overwrite entries. Review the change with `git diff` in the target repository.

### Use Case 4: Post-initialization readiness and consistency checks
You initialized or merged the kit and now need operational confidence before agent-driven delivery starts.
Problem statement: "I need a local readiness verdict plus deterministic instruction consistency checks before moving to ticket execution."

1. Run readiness report (from the kit folder):
```bash
python scripts/check_project.py --project-dir <target-repo-dir>
```
Expected end-result: `RESULT: PASS` or a `FAILED CHECKS` list with a fix for each item, plus the MANUAL VERIFICATION items for platform controls. The report includes the same governance-rule check as step 2, so a repository whose own `AGENTS.md` lacks the kit's gate rules fails here too.

2. Run instruction consistency check (from the kit folder):
```bash
python scripts/validate_instructions.py --project-dir <target-repo-dir>
```
Expected end-result: `RESULT: PASS` when invariant rules hold; otherwise an `ERRORS` list grouped by file, each with a fix.

3. Act on the results.
- **FAIL:** read the finding and fix the named file in your repository, then run both checks again until neither reports FAIL. The most common causes are:
  - *Missing gate wording in `AGENTS.md` or the PR/MR template* (rules `gates.required_markers`, `template.pr_required_fields`): merge mode kept your own file. Copy the missing wording from the kit's `template/` copy of that file.
  - *A required file is missing*: restore it from the kit's `template/` folder.
  - *A `TODO` in `docs/project-context.md` or `docs/implementation-planning-policy.md`*: only if you edited them; replace it with a real value.
- **MANUAL_VERIFICATION:** these are platform controls the scripts cannot see (for example branch protection and reviewer rules). Confirm each one in your platform and record it in the sign-off from `docs/onboarding/04-smoke-test.md`.
- **Warnings or onboarding notes about `TODO` placeholders:** resolve them before agents are enabled; add `--strict-placeholders` to `validate_instructions.py` to make them errors.

### Use Case 5: Validate task metrics records
You completed a ticket and need to confirm metrics evidence is valid before PR/MR handoff.
Problem statement: "I need a deterministic validation of the task metrics JSON record."

1. Try the script first on the example record that ships with the kit. Run from your repository root (the script was copied there by `init_project.py`):
```bash
python scripts/validate_metrics.py docs/examples/DEMO-123-metrics.json
```
Expected end-result: `RESULT: PASS`.

2. Validate your own record. `<TICKET-ID>` is a placeholder; use your real ticket id (for example `PROJ-123`). Start from `docs/templates/task-metrics.json` and replace every `REPLACE-ME` value, and save the record as `docs/agent-metrics/PROJ-123.json` (the validator rejects records that still contain `REPLACE-ME`):
```bash
python scripts/validate_metrics.py docs/agent-metrics/PROJ-123.json
```
Expected end-result: `RESULT: PASS` for a valid record, or an `ERRORS` list of field-level problems that must be corrected. A wrong or placeholder path is reported as such, not as a validation failure.

## Recommended sequence for adopting teams
1. Acquire the tagged starter ZIP, verify its checksum and extract it (see "Getting the starter kit").
2. Create `kit-config.json` and run the dry-run from Use Case 1 or Use Case 2 against the target repository.
3. Review conflicts and choose merge or approved overwrite path.
4. Apply initialization.
5. Run readiness and instruction checks (Use Case 4) and fix any FAIL results.
6. Complete manual approvals and smoke tests (`docs/onboarding/`).
7. Start bounded ticket workflow with human readiness and review gates.

**Not blanket Home Office authorisation.** Confirm service-specific policies and platform entitlements. Do not copy synthetic examples into production as measured evidence.
