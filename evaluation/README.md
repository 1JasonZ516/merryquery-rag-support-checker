# Evaluation Artifacts

This directory contains publication-safe summaries of the final frozen synthetic evaluation.

- [`methodology.md`](methodology.md) defines the task, labels, run procedure, comparisons, review, exclusions, and limitations.
- [`synthetic_case_index.csv`](synthetic_case_index.csv) lists the nine case purposes and frozen expected labels without publishing internal run envelopes.
- [`summarized_results.csv`](summarized_results.csv) records final per-case label and warning-presence comparisons for both runs plus the final review decision.

The final runs were `RUN-GROUP-905` and `RUN-GROUP-906`. Raw JSONL outputs, detailed execution metadata, and internal logs are intentionally excluded from this public repository. The published summaries were independently cross-checked against the frozen dataset, both raw run files, the final machine comparison, and the final human-review record during packaging.

All cases, sources, chunk text, and retrieval scores used in this evaluation were synthetic.
