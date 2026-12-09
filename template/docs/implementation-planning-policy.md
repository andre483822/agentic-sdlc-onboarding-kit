# Planning policy (complete and human-authorise)
- Design directory: `docs/designs/`
- Plan directory: `docs/plans/`
- Naming: `<TICKET-ID>-<short-slug>-design.md` and `<TICKET-ID>-<short-slug>-plan.md`
- Default mode: `human_review_required`
- Optional mode: `pre_authorised_execution` ONLY for named, human-authorised low-risk task categories
- Human authoriser, date and evidence: TODO
- Pre-authorised categories: TODO (blank means none)
- Excluded: architecture/security changes, migrations, production-impacting changes, new dependencies, material scope changes and unresolved requirements

Missing or ambiguous authorisation fails closed to `human_review_required`. Neither mode waives human ticket readiness, active branch, human PR/MR review or merge gates. Material plan deviations always require a human decision and updates to the SAME files.
