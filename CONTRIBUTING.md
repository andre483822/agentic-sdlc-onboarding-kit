# Contributing

1. Raise an issue explaining the proposed change and affected workflow.
2. Use a feature branch and PR. Update relevant docs and templates together.
3. Run `python scripts/validate.py` and `python -m unittest discover -s tests`.
4. Never weaken human approval gates or grant agent permissions through documentation alone.
5. For releases, update `CHANGELOG.md` and `VERSION`, validate locally, merge to `main`, then create and push matching tag `vX.Y.Z` to trigger GitHub release publication.
6. Human review is required for governance changes.
