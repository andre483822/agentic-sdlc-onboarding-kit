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
Problem statement: "I need to confirm the build output is reproducible and includes only template content."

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

## Adopter operations
For initializer, merge, overwrite, readiness, and project-level consistency workflows, use [template/ADOPTION_KIT_GUIDE.md](template/ADOPTION_KIT_GUIDE.md).

Maintainers should clone this repository. Adopting teams should normally use a tagged release ZIP rather than cloning this maintainer repository into an application codebase.
