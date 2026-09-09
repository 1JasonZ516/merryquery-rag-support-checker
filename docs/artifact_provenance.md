# Public Artifact Provenance

This repository was assembled from the final reviewed GEARS project artifacts after comparing final closure records, frozen data, two final run groups, human-review records, submitted deliverables, figures, and source history.

## Included

| Public artifact | Basis for inclusion |
| --- | --- |
| `assets/workflow.svg` | Newly prepared public-safe diagram based on the verified final workflow and explicit system boundary. |
| `assets/query-trace.png` | Final poster-ready screenshot from a local synthetic test; identity is redacted and the session label is truncated. |
| `assets/evidence-chunk.png` | Final poster-ready view of synthetic retrieved text and provenance. |
| `assets/evaluation-summary.png` | Final reviewed evaluation figure reflecting the post-fix runs and completed human review. |
| `poster/*.pdf` | Submitted student GEARS poster; contains synthetic/redacted test evidence. |
| `prototype/` | Student-authored, offline deterministic checker subset with no MerryQuery service or private-data dependency. |
| `examples/` and `evaluation/` | Sanitized derivatives of the frozen synthetic package and final reviewed comparison. |

## Excluded

- the full MerryQuery checkout and all production backend/frontend source;
- deployment and database configuration, environment templates, prompts, and service-provider code;
- raw run JSONL, execution metadata, logs, browser traffic, and internal closure archives;
- real or private student, instructor, course, account, session, and conversation data;
- full MerryQuery papers, which are cited by DOI instead;
- the presentation video and program-provided PDFs or templates;
- working drafts, superseded pre-fix evaluations, and duplicate assets.

These exclusions keep the portfolio focused and avoid redistributing private, mixed-ownership, or unnecessary material.
