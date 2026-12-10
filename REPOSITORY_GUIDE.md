# Agentic SDLC Onboarding Kit

A versioned, reviewable onboarding kit for engineering teams using VS Code, Jira or GitHub Issues, and GitHub or GitLab code repositories.

> **Important:** This kit is proposed guidance. It does not grant approval to run autonomous agents, connect enterprise systems or access Home Office data. Each adopting service must obtain the applicable approvals.

## Audience and scope
This guide is for maintainers and contributors of this repository.

For adopting teams integrating the starter kit into an application repository, use [template/ADOPTION_KIT_GUIDE.md](template/ADOPTION_KIT_GUIDE.md).

## Start here
1. Read [docs/01_Team_Leader_Quick_Start.docx](docs/01_Team_Leader_Quick_Start.docx).
2. Read [docs/02_Technical_Implementation_Guide.docx](docs/02_Technical_Implementation_Guide.docx).
3. Review [template/AGENTS.md](template/AGENTS.md), [template/docs/implementation-planning-policy.md](template/docs/implementation-planning-policy.md), and [template/docs/agent-governance/workflow-map.yaml](template/docs/agent-governance/workflow-map.yaml).
4. Review the adopter-facing guide at [template/ADOPTION_KIT_GUIDE.md](template/ADOPTION_KIT_GUIDE.md) to ensure packaged guidance stays aligned with tooling.

## Governance essentials
1. Agents may draft and elaborate tickets, but humans approve Ready for Delivery.
2. No implementation without approved ticket, active branch, and ticket-named design plus plan.
3. Default plan mode is human review; pre-authorised execution is limited, explicit, and never waives readiness or merge gates.
4. No silent scope expansion or material replanning.
5. Human review, merge, and Done gates stay in place.
6. Task metrics remain required project artefacts.

## Tracker selection note (maintainers)
Use this rule when advising adopters configuring `scripts/init_project.py --tracker`:

1. Use `jira` when an organisation already governs delivery through Jira workflows, permissions, and audit trails.
2. Use `github` when GitHub Issues is the approved single source of work-item truth and governance.
3. Use `tickets` only when neither Jira nor GitHub Issues is available or approved; governance evidence is then captured in repository-managed ticket files.

For `tickets` mode, keep one file per task under `tickets/` using this naming convention:
1. `<TICKET-ID>.md` for canonical local IDs (example: `tickets/PROJ-123.md`).
2. `<TEAM>-<NUMBER>.md` when teams use prefixed identifiers (example: `tickets/PLAT-42.md`).
3. If no external ID exists, use `LOCAL-<NUMBER>-<short-slug>.md` (example: `tickets/LOCAL-17-add-smoke-tests.md`).

The filename ticket ID/slug should match related design/plan/metrics artefact naming where possible.

## Repository structure
1. [docs/](docs/): guidance, handover context, and Word guides.
2. [template/](template/): adopting-project files shipped in the starter ZIP.
3. [scripts/](scripts/): maintainer tooling, including init, readiness, and consistency validation.
4. [tests/](tests/): packaging and governance tests.
5. [.github/workflows/](.github/workflows/): CI validation and release workflows.

## Command catalog
Use this as the single maintainer command reference.

1. `python scripts/validate.py`
Purpose: validate maintainer repository structure, JSON integrity, metrics sample, and instruction consistency checks.

2. `python -m unittest discover -s tests -v`
Purpose: run full automated tests for initialization, readiness, instruction consistency, metrics, packaging, and workflow guardrails.

3. `python scripts/build.py`
Purpose: build deterministic starter ZIP from template and write checksum.

4. `python scripts/init_project.py ...`
Purpose: maintainer-developed initializer used by adopting teams; behavior and usage scenarios are documented in [template/ADOPTION_KIT_GUIDE.md](template/ADOPTION_KIT_GUIDE.md).

5. `python scripts/check_project.py --project-dir <path> --output <text|json>`
Purpose: maintainer-developed readiness checker used by adopting teams.

6. `python scripts/validate_instructions.py --project-dir <path> --output <text|json>`
Purpose: deterministic cross-file governance and consistency checks.

## Usage

### Use case 1: Maintainer baseline validation and build
You are preparing a release and need evidence that the kit is internally consistent and releasable.
Problem statement: "Before tagging or publishing, I need to prove the maintainer repository passes validation, tests, and build deterministically."

1. Run:
```bash
python scripts/validate.py
```
Expected end-result: baseline validation passes.

2. Run:
```bash
python -m unittest discover -s tests -v
```
Expected end-result: full automated suite passes.

3. Run:
```bash
python scripts/build.py
```
Expected end-result: dist/agentic-sdlc-starter-vX.Y.Z.zip and matching .sha256 are produced.

### Use Case 2: Verify release artifact quality
You need to verify release artifact determinism and packaging scope after changes.
Problem statement: "I need to confirm the build output is reproducible and includes template content plus adopter tooling scripts."

1. Run build twice and compare checksum files:
```bash
python scripts/build.py
python scripts/build.py
```
Expected end-result: stable ZIP artifact and deterministic checksum output in [dist/](dist/).

### Use Case 3: Validate contributor change set before PR
You are reviewing a branch and need quick confidence that governance checks are still enforced.
Problem statement: "I need one local sequence that catches policy, test, and packaging regressions before opening PR."

1. Run:
```bash
python scripts/validate.py && python -m unittest discover -s tests -v && python scripts/build.py
```
Expected end-result: all commands pass with no policy/test/build regressions.

## Release and distribution workflow
Use case: You need to publish a new downloadable starter-kit version in GitHub Releases.
Problem statement: "I need a deterministic process from version bump to tagged release so adopters can download the ZIP artifact."

### Preconditions
1. All intended changes are merged to [main](main).
2. Local repository is clean and up to date.
3. You have permission to push tags and create releases in GitHub.

### Step-by-step release process
1. Choose next semantic version and update release metadata.
```bash
# Example: 1.1.0
echo "1.1.0" > VERSION
```
Also update [CHANGELOG.md](CHANGELOG.md) for the same version.

Expected end-result: [VERSION](VERSION) and [CHANGELOG.md](CHANGELOG.md) describe the same release.

2. Run release validation locally.
```bash
python scripts/validate.py
python scripts/validate_instructions.py --project-dir template
python -m unittest discover -s tests -v
python scripts/build.py
```

Expected end-result: all checks pass and [dist/](dist/) contains `agentic-sdlc-starter-vX.Y.Z.zip` plus `.sha256`.

3. Commit versioning changes on main.
```bash
git add VERSION CHANGELOG.md
git commit -m "Release v1.1.0"
git push origin main
```

Expected end-result: main contains the release metadata commit.

4. Create and push a matching Git tag.
```bash
git tag v1.1.0
git push origin v1.1.0
```

Expected end-result: GitHub Actions release workflow is triggered by tag push.

5. Confirm GitHub release publication.
Release automation lives in [.github/workflows/release.yml](.github/workflows/release.yml), which:
1. verifies `v$(cat VERSION)` equals tag name,
2. runs validate, instruction checks, tests, and build,
3. publishes `dist/*.zip` and `dist/*.sha256` to the GitHub Release.

Expected end-result: a GitHub Release named `vX.Y.Z` exists with downloadable starter ZIP and checksum.

### Download path for adopters
Adopting teams should retrieve assets from GitHub Releases:
1. Open repository Releases.
2. Select release `vX.Y.Z`.
3. Download `agentic-sdlc-starter-vX.Y.Z.zip` and `agentic-sdlc-starter-vX.Y.Z.zip.sha256`.

## Adopter operations
For initializer, merge, overwrite, readiness, and project-level consistency workflows, use [template/ADOPTION_KIT_GUIDE.md](template/ADOPTION_KIT_GUIDE.md).

Maintainers should clone this repository. Adopting teams should normally use a tagged release ZIP rather than cloning this maintainer repository into an application codebase.
