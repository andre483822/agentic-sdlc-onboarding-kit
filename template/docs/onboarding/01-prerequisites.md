# Step 1: Prerequisites and approvals
1. Identify service owner, Engineering Lead, Product/BA approver, reviewer, security/platform contact.
2. Confirm approved AI product, model, VS Code extension, data classification, hosting and information boundary.
3. Confirm Jira Cloud/Data Center, GitHub Issues, or local `tickets/` files as work-item source of truth, and GitHub/GitLab as code host.
4. Obtain explicit approval for agent ticket creation, comments, transitions, branches, commits, PR/MR and any network tools **individually**.
5. Ensure a human-only readiness approval and protected merge/Done controls; check alternate connector identities and automation rules.
6. Choose a low-risk repository and 2-3 bounded backlog tasks. Agree baseline metrics and reviewer capacity.

**Stop if:** autonomy is not approved, identity is shared/untraceable, secrets/data boundaries are unresolved, or human-only transitions cannot be enforced.

Home Office alignment: validate against the service's current governance. A service-specific Jira guide may use Product Backlog -> In Refinement -> Ready for Delivery -> In Progress -> In Review/Test -> Done; do not assume this is universal.
