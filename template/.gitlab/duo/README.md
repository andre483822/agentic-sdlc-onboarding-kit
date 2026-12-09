# GitLab Duo configuration notes
`AGENTS.md` at repository root is the shared policy entry point where supported by the installed GitLab Duo version. The `.agents/roles/*.md` prompts are portable role templates, **not** registered GitLab workspace subagents. If you choose GitLab Developer Flow workspace subagents, adapt each prompt to the documented `.agents/agents/<name>.md` schema and explicit tool list for your version, then review with the GitLab administrator. Do not invent or activate flow YAML without platform validation.

Official references:
- https://docs.gitlab.com/user/duo_agent_platform/customize/agents_md/
- https://docs.gitlab.com/user/duo_agent_platform/customize/workspace_subagents/
- https://docs.gitlab.com/user/duo_agent_platform/customize/
