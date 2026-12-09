# Agentic SDLC | Unified Repository Starter Kit (v1.0)

**Read the documents first:** `01_Team_Leader_Quick_Start.docx` then `02_Technical_Implementation_Guide.docx` in the parent package. This repository folder is the implementation asset set. It combines the previous starter kit and planning/design add-on into one consistent, non-duplicated baseline.

## Ten-step adoption path
1. **Approve scope:** Confirm service, approved AI tool/model, data boundary, team owner and permitted autonomy. (`docs/onboarding/01-prerequisites.md`)
2. **Install and configure:** Copy this `repository/` folder contents into the project root, review existing controls and complete TODO fields. (`docs/onboarding/02-configuration.md`)
3. **Connect tools:** Choose Jira OR GitHub Issues as authoritative ticket source; GitHub OR GitLab as code host. Configure approved identity, connectors, audit and workflow. (`docs/onboarding/03-connectors.md`)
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

**Not blanket Home Office authorisation.** Confirm service-specific policies and platform entitlements. Do not copy synthetic examples into production as measured evidence.
