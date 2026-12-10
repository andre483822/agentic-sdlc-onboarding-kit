# Changelog

## 1.1.8
- `init_project.py`: the RESULT line is now one clear sentence, including when conflicting files need a manual merge.
- `check_project.py`: readable names for governance rule failures; next steps no longer point back and forth between the two checkers.
- `validate_instructions.py`: clearer remediation that says to copy the missing wording from the kit's `template/` copy.
- `validate_metrics.py`: rejects records that still contain `REPLACE-ME` placeholders; removed the duplicate `PASS:` line.
- `build.py`: text files in the ZIP use Unix line endings, so Windows and Linux builds produce the same archive.
- Adopter guide: note about replacing `REPLACE-ME` values before validating a metrics record.

## 1.1.7
- All scripts now print a header (script name, purpose, kit version), numbered progress, and a final `RESULT:` line; `--output json` still prints only JSON.
- `init_project.py`: per-file notes, named overwritten files, conflict guidance and `PASS WITH ACTION NEEDED`, next-step commands, accurate `target_was_nonempty`, BOM-tolerant config files, one-line argument errors.
- `check_project.py`: failures and manual checks first, passing checks collapsed (`--verbose`), readable names and relative paths, and a governance-rule check shared with `validate_instructions.py` so the two tools agree.
- `validate_instructions.py`: findings grouped by file, remediation points to the kit's `template/` copy.
- `validate_metrics.py`: friendly messages for placeholder, missing, folder, invalid JSON and non-object inputs.
- `build.py` ships `VERSION` in the ZIP; `validate.py`, `build.py` and `release_check.py` use the same output style.
- Adopter guide: "Reading the output", checksum True/False check, CLI download, metrics example, accurate FAIL guidance.

## 1.1.6
- Reworked `ADOPTION_KIT_GUIDE.md` for adopters: added prerequisites, checksum and extract steps (bash and PowerShell), a config-file Quick Start, and a table of where each script lives and runs.
- Made `init_project.py` the single supported install path and warned against copying the ZIP contents by hand.
- Removed stale references (version in title, "Session 2", reading maintainer docs first) and OS-specific `/tmp` examples.
- Added an overwrite dry-run step, a clean-working-tree precondition, and guidance for acting on FAIL and MANUAL_VERIFICATION results.

## 1.1.5
- Rewrote the release workflow in `REPOSITORY_GUIDE.md`: release branch and PR, merge, preflight, explicit tag push, and publication checks.
- Documented that `git push origin main` does not push tags and that the release workflow only runs for a pushed `vX.Y.Z` tag.
- Added a release troubleshooting table and a tag recovery procedure.
- Added `scripts/release_check.py`, a read-only preflight that checks VERSION, CHANGELOG, branch, remote state and tag placement, and prints the exact tag commands.
- Added tests for the release preflight.

## 1.1.4
- Fixed starter ZIP packaging so the extracted `scripts/init_project.py` can find its `template/` files.
- Made `init_project.py` report missing or empty template directories instead of returning an empty successful summary.
- Expanded `init_project.py --help` to show required options, defaults, accepted values, and which values are organisation-specific.
- Improved initializer validation with clearer guidance on valid values for missing, empty, or invalid options.
- Added validation for JSON config files, covering unknown or duplicate keys, null values, wrong value types, and invalid list entries.
- Added stricter repository URL validation, including malformed hosts and ports and incomplete `git@host:path` values.
- Documented all initializer options, accepted values, defaults, and config precedence in `template/ADOPTION_KIT_GUIDE.md`.
- Added tests for packaged initializer execution, help output, invalid CLI/config values, conditional mode requirements, and missing template handling.
  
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
