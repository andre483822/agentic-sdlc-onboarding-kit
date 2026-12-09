---
name: task-metrics
description: Collect and validate a structured agent-supported delivery task metrics artefact.
---
# Task metrics
Start from `docs/templates/task-metrics.json`. Record ticket and branch, planned human effort with assumptions, observed UTC start/end and elapsed seconds, token counters only if exposed, design questions, tests, PR/MR, human review effort if supplied, and limitations. Never invent data. Save `docs/agent-metrics/<TASK-ID>.json`; run `python scripts/validate_metrics.py <path>`; link from PR/MR.
