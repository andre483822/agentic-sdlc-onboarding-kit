---
name: implementation-planning
description: Prepare ticket-linked summary design and high-level implementation plan with review gates before coding.
---
# Implementation planning

1. Verify approved ticket, active feature branch, and repository planning policy.
2. Draft and save `docs/designs/<TICKET-ID>-<slug>-design.md` and `docs/plans/<TICKET-ID>-<slug>-plan.md` using the repository templates.
3. Link both artefacts to ticket and metrics record; commit to feature branch.
4. If human review required, wait for explicit approval before coding.
5. If pre-authorised for this bounded task category, proceed without a separate plan review but follow the written plan exactly.
6. Stop and seek human decision on material deviation, new requirements, unapproved architecture changes or unresolved design questions. Update the same plan/design files only after approval.
7. At handoff compare plan to actual changes, including tests, approved deviations and metrics.
