# Agentic SDLC | Canonical project instructions

Complete `docs/project-context.md` and `docs/implementation-planning-policy.md` before enabling agents. This file is the single authoritative operating policy. Role prompts and platform-specific instructions MUST defer to it.

## Authority and gates
1. Use only approved models, identities, connectors, data and actions. The team must verify its Home Office/service-specific authorisation; these files do not grant permissions.
2. BA/lead agents MAY create and elaborate To Do / In Refinement tickets, including scope, acceptance criteria, sources, assumptions, risks and unanswered questions. They MUST NOT approve their own ticket or move it to Ready for Delivery (the human-owned Definition of Ready gate).
3. Implementation requires a human-approved Ready for Delivery ticket with explicit acceptance criteria AND an active isolated feature branch or verified platform-managed task workspace. No code edits or implementation status changes until both gates pass. A BA agent can perform read-only refinement before this gate.
4. Treat approved ticket scope as fixed. Never invent business rules, silently expand features or modify acceptance criteria. Material gaps, scope changes or design conflicts require a documented human decision; suggest separate linked tickets for enhancements.
5. Before coding, create BOTH `docs/designs/<TICKET-ID>-<slug>-design.md` and `docs/plans/<TICKET-ID>-<slug>-plan.md` on the task branch, using the templates. Include acceptance-criteria traceability, high-level steps, tests, risk, estimated human effort and assumptions. Link both files from the ticket and PR/MR; commit the artefacts to the branch.
6. Default plan review is `human_review_required`. Only a named human owner may pre-authorise `pre_authorised_execution` for specific bounded task categories in `docs/implementation-planning-policy.md`. This waives ONLY separate plan review, never ticket approval, protected branch controls or human PR/MR acceptance. If authorisation is absent, STOP and wait for plan review.
7. Implement against the documented plan. Minor execution details may be logged; material replanning, new requirements, security/architecture changes or failed assumptions require STOP, human decision and revision of the SAME named plan/design files before resuming.
8. Move to In Progress only when approved execution actually begins and permitted status transition exists. Use meaningful issue comments at start, blocker, material decision, resolution and handoff. After coding and approved checks, create a draft PR/MR and hand off to In Review/Test (or mapped Ready for Test). Never self-approve, merge, deploy or mark Done.
9. Maintain `docs/agent-metrics/<TICKET-ID>.json` as project evidence: ticket/branch, design/plan paths, approval, human effort estimate (not measured savings), observed UTC timestamps and elapsed time, token counters only if available, unanswered design questions, tests, PR/MR, human review/rework if supplied and limitations. Use null for unknowns. Validate with `python scripts/validate_metrics.py <path>`.
10. Propose reusable learning as reviewed updates to instructions, skills or hooks. Do not persist raw session transcripts as canonical team knowledge.

## Source of truth
- Ticket/acceptance criteria: authoritative Jira OR GitHub Issues OR local ticket files in the repository (select one in `docs/project-context.md`).
- Status mapping: `docs/agent-governance/workflow-map.yaml`; actual platform transitions and permissions override illustrative labels.
- Planning mode: `docs/implementation-planning-policy.md`.
- Role prompts: `.agents/roles/` are examples, not automatically registered agents.
- Code and reviews: protected branch, CI/CD and human reviewer controls.

## Stop conditions
Unapproved tool/model/data; missing ticket approval or branch; missing design/plan; missing plan review authorisation; scope ambiguity; security issue; unapproved deviation; failed required check; attempted permission escalation. Escalate with evidence, never work around gates.
