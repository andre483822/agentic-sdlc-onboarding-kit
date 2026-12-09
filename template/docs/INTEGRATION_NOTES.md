# Integrating with the existing starter kit

Update the following existing files when merging this overlay:
- `AGENTS.md`: merge the planning policy, not replace the established ticket/branch, scope and metrics rules.
- `.agents/roles/developer.md`: add a mandatory pre-coding design/plan stage and review-mode decision.
- `docs/onboarding/02-configuration.md`: select design/plan directories and configure review mode.
- `docs/onboarding/04-smoke-test.md`: test missing plan, human review mode, pre-authorised mode and material deviation stops.
- `.github/pull_request_template.md` and `.gitlab/merge_request_templates/Agent_Delivery.md`: add links to ticket-named design and plan and an approved deviation summary.
- `docs/agent-metrics/SCHEMA.md`: add `design_path`, `plan_path`, `plan_review_mode`, `plan_approval_reference`, and `approved_plan_deviations` as optional, reviewed evidence fields.

**Recommended workflow:** Human-approved Ready for Delivery ticket -> active task branch -> summary design + high-level plan committed -> review gate (or explicitly pre-authorised execution) -> implement without silent replanning -> tests + metrics -> human PR/MR review.
