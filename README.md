# MerryQuery RAG Support Checker

### An Instructor-Facing Support & Consistency Checker for Retrieval-Augmented Educational Agents

Summer 2026 · NC State GEARS Online Program

![System workflow](assets/workflow.svg)

## Overview

[MerryQuery](#merryquery) is an educational AI system developed by researchers at North Carolina State University. This repository is **not** the official MerryQuery repository and does not contain its production codebase.

During a bounded Summer 2026 GEARS research and development project, I investigated how an instructor could inspect whether the evidence retrieved for a RAG response is sufficiently supportive and internally consistent. I developed a Support Checker and per-response Query Trace, evaluated a deterministic offline baseline on synthetic cases, and integrated the resulting trace workflow in a local MerryQuery development environment.

This public repository contains the publication-safe project narrative, decision framework, synthetic examples, evaluation summaries, a small standalone checker prototype, selected visuals, and the final poster.

## At a Glance

- 9 frozen synthetic evaluation cases
- 2 independent formal runs
- 9/9 decision reproducibility
- 8/8 Support agreement per run
- 8/8 Consistency agreement per run
- 9/9 warning-presence agreement per run
- 9/9 documented single-reviewer human-review PASS

## Motivation

A citation shows where a response may have drawn information from; it does not show whether the retrieved set actually covers the question. Retrieved chunks can look relevant while remaining incomplete, ambiguous, mutually incompatible, or difficult to assess.

This project asks whether those evidence-level conditions can be surfaced before an instructor relies on a generated response. The checker is deliberately limited to retrieved evidence: it does not certify the correctness of the final answer or replace instructor judgment.

## Evaluation Questions

1. Can an instructor-facing checker determine whether retrieved evidence sufficiently supports the requirements expressed by a student query?
2. Can it distinguish compatible evidence, material conflicts, and cases where consistency cannot be assessed?
3. Are the checker’s decisions reproducible across repeated executions of a frozen evaluation set?

## What I Built

The project separates the existing RAG pipeline from the added evidence-audit path:

```text
Student Query → Retrieval → Ordered Top-k Chunks → RAG Answer + Citation
                                               ↓
                                      RAG Support Checker
                                               ↓
                           Support · Consistency · Rationale · Warning
                                               ↓
                                  Stored Instructor Query Trace
```

The public [`prototype/`](prototype/) directory contains the deterministic checker core used for the synthetic baseline. It accepts a query plus ordered synthetic chunks and returns Support, Consistency, a grounded rationale, an optional warning, and cited chunk IDs. It is intentionally independent of MerryQuery production services.

In the private development environment, the broader GEARS work also connected checker results to stored, per-turn Query Traces and an instructor review interface. Local browser validation used a synthetic test document; it was not a production deployment or a real-student experiment.

## Decision Framework

### Support

| Label | Operational definition |
| --- | --- |
| **Sufficient** | Every query-derived requirement is covered by answer-bearing evidence, unless a material conflict caps the result at `Partial`. |
| **Partial** | Some requirements are covered, but an important non-exact requirement or boundary is missing; materially conflicting evidence is also capped at this label. |
| **Insufficient** | There is no answer-bearing coverage, the query has unresolved reference ambiguity, or a critical exact value such as a filename or version is absent. |

### Consistency

| Label | Operational definition |
| --- | --- |
| **Consistent** | At least two comparable claims about the same facet are compatible after their conditions are considered. |
| **Conflicting** | Comparable claims make materially incompatible statements about the same rule or value. |
| **Not Assessable** | Fewer than two usable comparable claims exist, chunks address different subrequirements, or the query itself is ambiguous. |

Warnings follow the final evaluation contract: a warning is required when Support is not `Sufficient` or Consistency is `Conflicting`. `Sufficient / Not Assessable` does not itself trigger a warning.

The complete frozen rule definitions are documented in [`docs/system_design.md`](docs/system_design.md).

## System Workflow

The checker evaluates the final retrieved context rather than the generated answer. The trace preserves the query snapshot, labels, rationale, warnings, retrieval provenance, and selected chunks for instructor inspection.

![Sanitized instructor Query Trace](assets/query-trace.png)

The image is from a local development test using a synthetic document, redacted user identity, and a truncated synthetic session label. It demonstrates the review surface, not production deployment.

## Example

All examples are synthetic; retrieval scores are mock provenance values, not evidence-quality ground truth.

### Sufficient and consistent

**Query:** Does `clc` remove variables from the MATLAB workspace?

Two ranked chunks independently state that `clc` clears the Command Window but leaves workspace variables intact. The checker returns:

```json
{
  "support": "Sufficient",
  "consistency": "Consistent",
  "rationale": "SYN-01-C1 and SYN-01-C2 cover all detected query requirements and make compatible claims.",
  "warning": null
}
```

### Partial and conflicting

**Query:** Are late submissions accepted for Project 2?

An archived synthetic policy permits late work, while a current synthetic policy rejects it without prior approval. The checker preserves the conflict:

```json
{
  "support": "Partial",
  "consistency": "Conflicting",
  "rationale": "SYN-07-C1 and SYN-07-C2 make materially incompatible claims about the same rule, so the retrieved evidence supports only a partial assessment.",
  "warning": "Conflicting evidence requires instructor review; it does not establish that an answer is wrong."
}
```

Full retrieved chunks and outputs are available in [`examples/`](examples/), including a third case with a missing time-boundary rule.

## Evaluation

The frozen package contains nine synthetic query-and-chunk cases. The final checker was run twice in separate run groups, producing 18 records. Expected labels were not available to the checker and were loaded only after raw outputs had been saved for comparison.

| Metric | Verified result |
| --- | ---: |
| Frozen synthetic cases | 9 |
| Independent formal runs | 2 |
| Executions / recorded errors | 18 / 0 |
| Decision reproducibility | 9/9 cases |
| Support agreement | 8/8 per run |
| Consistency agreement | 8/8 per run |
| Warning-presence agreement | 9/9 per run |
| Single-reviewer human review | 9/9 PASS |

Support and Consistency agreement compare checker labels with the frozen expected labels. `SYN-09`, a pre-registered ambiguous-query case, was executed twice, reproduced, reviewed, and included in warning agreement. It was excluded only from the simple Support and Consistency agreement denominators because its frozen configuration sets `include_in_label_agreement=false`.

Human review was completed by the project author after the final runs. It checked both runs across Support, Consistency, warning, rationale grounding, evidence gaps, and chunk references; it should be interpreted as a documented single-reviewer check, not an independent inter-rater study.

See [`evaluation/methodology.md`](evaluation/methodology.md), [`evaluation/summarized_results.csv`](evaluation/summarized_results.csv), and the per-case [`evaluation/synthetic_case_index.csv`](evaluation/synthetic_case_index.csv).

![Reviewed synthetic evaluation summary](assets/evaluation-summary.png)

## Results

Within the frozen nine-case suite, the deterministic decisions reproduced exactly across the two final runs, and the included cases matched the pre-registered Support and Consistency labels. Warning presence matched all nine expected cases in each run after the final generic warning-contract correction.

These results are prototype-level evidence about a small, controlled synthetic suite. They do not establish production accuracy, statistical significance, broad generalizability, improved classroom outcomes, or guaranteed answer correctness.

## Limitations

- Nine curated synthetic cases provide limited coverage of possible queries, documents, and retrieval failures.
- Deterministic rules improve repeatability but do not demonstrate robustness to open-ended language or diverse course domains.
- The final human review was performed by one reviewer who was also the project author.
- Local integration and browser checks used synthetic test material and do not establish production readiness.
- The checker depends on the retrieved set: missing, stale, or poorly segmented source material constrains its judgments.
- This repository excludes the private MerryQuery codebase and therefore cannot reproduce the complete integrated system.

Further detail is in [`docs/limitations.md`](docs/limitations.md).

## My Contributions

Git history, final closure records, and submitted project materials support the following contributions:

- formulated the instructor-facing retrieved-evidence support and consistency problem;
- designed and implemented the deterministic Support / Consistency checker and strict input/output contracts;
- created the synthetic evaluation workflow, ran the final two-run evaluation, corrected cross-case rationale contamination and the warning contract, and completed the documented human review;
- implemented backend persistence and staff retrieval for per-turn Query Traces in the project development branch;
- implemented the instructor-facing Query Trace view and its test coverage;
- separated embedding and chat-completion gateway configuration to recover local RAG testing;
- prepared the final research poster and presentation.

These are bounded contributions around MerryQuery. I did not create or own the MerryQuery system as a whole.

## MerryQuery

MerryQuery is a separate educational AI research system developed by the NC State research team. The original MerryQuery paper is authored by Benyamin Tabarsi, Aditya Basarkar, Xukun Liu, Dongkuan (DK) Xu, and Tiffany Barnes. Related public research includes:

1. B. Tabarsi, A. Basarkar, X. Liu, D. Xu, and T. Barnes, “MerryQuery: A Trustworthy LLM-Powered Tool Providing Personalized Support for Educators and Students,” *AAAI-25* (2025). [doi:10.1609/aaai.v39i28.35372](https://doi.org/10.1609/aaai.v39i28.35372)
2. B. Tabarsi, “Developing LLM-Powered Trustworthy Agents for Personalized Learning Support,” *AAAI-25 Doctoral Consortium* (2025). [doi:10.1609/aaai.v39i28.35228](https://doi.org/10.1609/aaai.v39i28.35228)
3. B. Tabarsi, “MerryQuery in the Loop: How Students Use and Perceive a GenAI-Powered Assistant in an Introductory Programming Course,” *SIGCSE TS 2026* (2026). [doi:10.1145/3770761.3777164](https://doi.org/10.1145/3770761.3777164)

The papers are cited rather than redistributed here.

## Reproducibility

Publicly reproducible components include the decision rules, strict schemas, three complete synthetic inputs, checker execution, case design summary, comparison table, and evaluation methodology.

```bash
cd prototype
python3 -B -m src.checker \
  --input data/case-sufficient.json \
  --run-id PUBLIC-DEMO-001 \
  --run-timestamp 2026-08-06T08:56:44Z
python3 -B -m unittest -v test_smoke.py
```

The prototype requires Python 3.11 or newer and no third-party packages. It does not reproduce the private MerryQuery retrieval, generation, persistence, or instructor UI stack. Raw internal logs are intentionally excluded.

## Poster

The publication-safe final GEARS poster is available as [`poster/merryquery-rag-support-checker-gears-2026.pdf`](poster/merryquery-rag-support-checker-gears-2026.pdf). Its UI evidence uses synthetic test material and redacted identifiers.

## Acknowledgments

This project was completed through the Summer 2026 NC State GEARS Online Program. I thank Dr. Dongkuan (DK) Xu for project mentorship, Benyamin Tabarsi for technical and research guidance, and the MerryQuery research team for the system context that made this bounded project possible.

## Repository Notice

This is an independent GEARS project portfolio, not an official MerryQuery distribution. Ownership and reuse boundaries are described in [`NOTICE.md`](NOTICE.md). No blanket open-source license is applied to the mixed research materials in this repository.
