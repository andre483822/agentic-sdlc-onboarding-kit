# Agentic SDLC Onboarding Kit

A versioned, reviewable onboarding kit for engineering teams using VS Code, Jira or GitHub Issues, and GitHub or GitLab code repositories.

> **Important:** This kit is proposed guidance. It does not grant approval to run autonomous agents, connect enterprise systems or access Home Office data. Each adopting service must obtain the applicable approvals.

## Start here
1. Read [Team Leader Quick Start](docs/01_Team_Leader_Quick_Start.docx).
2. Follow [Technical Implementation Guide](docs/02_Technical_Implementation_Guide.docx).
3. Read [template README](template/README.md), then configure the project-specific `TODO` values.
4. For an existing project, download the **starter ZIP** from a tagged release and merge its contents into the repository. Do not overwrite existing instructions, CI or security controls blindly.
5. Run the smoke tests, confirm permissions and human approval gates, then trial a bounded task.

## Build and release
- `python scripts/validate.py` checks required files, JSON and the metrics validator.
- `python scripts/build.py` packages only the contents of `template/` into `dist/agentic-sdlc-starter-vX.Y.Z.zip`, plus a SHA-256 checksum.
- GitHub Actions validates pull requests. A `vX.Y.Z` tag triggers a release workflow that builds the ZIP and publishes it to a GitHub Release.

## Governance essentials
- Agents may draft and elaborate tickets, but **humans approve Ready for Delivery**.
- No implementation without an approved ticket, active task branch, ticket-named design and implementation plan.
- Human plan review is the default; explicit human pre-authorisation may allow a bounded task to proceed without separate plan review.
- No silent scope expansion or material replanning.
- Human review/merge/Done gates remain in place.
- Agent task metrics are recorded as project artefacts, with missing values recorded honestly.

## Repository organisation
- `docs/`: editable guidance documents.
- `template/`: files intended for adopting application repositories.
- `scripts/`: maintainers' build and validation tools.
- `tests/`: checks for packaging and policy invariants.
- `.github/workflows/`: validation and versioned releases.

Maintainers should clone this repository. Adopting teams should normally use a tagged release ZIP, not clone the maintainer repository into their application.
