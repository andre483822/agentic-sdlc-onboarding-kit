# Step 3: Connect work-item and code platforms

## Jira as source of truth
1. Ask Jira admin: Cloud or Data Center? Base URL, project keys, issue types, required fields, workflow transitions and transition IDs.
2. Select an **approved** Jira integration for your agent (managed connector, approved MCP server or REST adapter). Do not assume the IDE has a built-in Jira connector.
3. Provision an auditable scoped app/workload identity; grant only needed Browse, Create/Edit issue, Add comment and **selected** Transition permissions. Keep readiness approval transition human-only.
4. Configure the connector outside the repository using the platform's secret store. Do not commit tokens or paste credentials into prompts.
5. Test read, draft ticket creation in To Do, refinement comment, transition discovery and a permitted non-approval transition in a sandbox project. Verify the agent **cannot** transition to Ready for Delivery.
6. In Jira Cloud REST v3, issue creation uses `/rest/api/3/issue`, comments use issue comment resources, and transitions are discovered/performed using issue transitions endpoints. Cloud v3 rich-text bodies use Atlassian Document Format; Data Center API differs. Use official docs rather than hard-coded sample credentials.

## GitHub Issues as source of truth
1. Confirm repository/organisation approval for the coding agent and/or GitHub App. Define issue authoring vs approval ownership.
2. Use approved native issue assignment or scoped integration. Apply human-owned approval label/field or review convention; do not let the agent set its own ready-for-delivery approval.
3. Set branch rulesets, required checks and reviewer approvals. Test issue -> isolated branch -> draft PR -> human review.

## Local tickets folder as source of truth (no Jira/GitHub Issues)
1. Use a repository `tickets/` folder with one markdown file per task (for example `tickets/PROJ-123.md`).
2. Record required fields in each ticket file: scope, acceptance criteria, readiness approval evidence, branch, design/plan links, status transitions, and completion notes.
3. Keep human-only readiness and merge/Done gate evidence explicit in ticket updates.
4. Ensure workflow map `source_of_truth` is set to `tickets` and keep audit trail in git history.

## GitLab code host
1. Confirm instance, version, Duo features, runner and approved model/identity.
2. Apply protected branch and MR approval rules. Confirm agent capabilities and `AGENTS.md` support for the installed version.
3. Test isolated branch -> MR -> CI -> human review, and link MR to authoritative Jira/GitHub issue.

## Mixed Jira + GitLab example
Jira `PROJ-123` is authoritative. Agent reads approved ticket, works on `feature/PROJ-123-unit-tests` in GitLab, opens a draft MR, links MR and metrics artefact in a Jira comment, then hands off for human test/review. No duplicate issue is created in GitHub.

## Official setup references
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/
- https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/
- https://docs.github.com/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions
- https://docs.gitlab.com/user/duo_agent_platform/customize/agents_md/
- https://docs.gitlab.com/user/duo_agent_platform/customize/

**Important:** No live connector or credentials are installed by this starter kit.
