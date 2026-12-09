# Illustrative example, not a real Home Office project
- BA agent drafts `DEMO-123` in In Refinement; human reviews and explicitly approves Ready for Delivery.
- Developer agent checks active branch `feature/DEMO-123-tests`, creates a plan and metrics record.
- Agent starts work, posts a concise comment, implements only approved test coverage, runs checks and opens a draft MR.
- Agent hands off to In Review/Test; human reviewer tests and decides whether to merge/close.
- Additional feature idea is logged as a linked proposal, not silently implemented.
- Numbers in the sample metrics file are synthetic and must not be reported as observed value.
