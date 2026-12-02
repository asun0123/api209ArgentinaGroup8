# API-209 / DEV-401 — Argentina, Group 8

Code supporting the group policy memo on teacher careers, instructional time and provincial wage bargaining.

## Memo reproduction package

Start with [memo_reproduction/README.md](memo_reproduction/README.md). It includes:

- Aprender 2024 instructional-time and score analysis source;
- the bargaining game, fiscal-volatility robustness and episode-based bonus scenarios;
- Aprender 2023 training-motivation and unmet-training-demand logits;
- RA post trends, PISA appraisal consequences and partial legal-text diagnostics;
- data-source instructions, an appendix-to-code map, aggregate reference outputs and validation status.

Quick start:

```bash
cd memo_reproduction
python -m pip install -r requirements.txt
python strikes_branch/nash_bargaining/reproduce_memo.py
Rscript scripts/reproduce_descriptives.R
python scripts/validate_submission.py
```

Full microdata reruns need the original datasets described in [DATA_SOURCES.md](memo_reproduction/DATA_SOURCES.md). Raw student/teacher data and fitted model caches are not part of the reproduction package.

## Original teammate package

[strikes_branch_package/](strikes_branch_package/) is the original package uploaded by the team. It is retained unchanged. The memo reproduction directory contains a portable analysis copy plus the final scenario conversion and documented evidence boundaries.
