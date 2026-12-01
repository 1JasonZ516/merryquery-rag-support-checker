# MerryQuery RAG Support Checker

[![Prototype smoke tests](https://github.com/1JasonZ516/merryquery-rag-support-checker/actions/workflows/smoke.yml/badge.svg?branch=main)](https://github.com/1JasonZ516/merryquery-rag-support-checker/actions/workflows/smoke.yml)

During the Summer 2026 NC State GEARS program, I developed a deterministic checker for assessing the support and consistency of retrieved evidence in educational RAG. I also implemented per-turn Query Trace persistence and an instructor-facing review interface in the local MerryQuery development environment.

This repository presents the standalone checker, its frozen synthetic evaluation, and selected artifacts from the integration work.

[Run the checker](#quick-start) · [Inspect the evaluation](#evaluation)

## Contributions

- Defined Support and Consistency as separate decisions. I implemented a deterministic checker with strict JSON contracts for the query, retrieved chunks, labels, rationale, warning, and cited chunk IDs.
- Built the frozen synthetic evaluation workflow and ran two independent formal runs. I corrected cross-case rationale contamination and the warning contract before the final runs.
- Implemented per-turn Query Trace persistence, staff retrieval of stored traces, an instructor-facing trace view, and tests in the local MerryQuery development branch.
- Separated embedding and chat-completion gateway settings to restore local RAG testing. I presented the work in the [final GEARS poster](poster/merryquery-rag-support-checker-gears-2026.pdf) and research presentation.

## Workflow and decisions

The checker receives the student query and the final ordered retrieved chunks. Support records query requirement coverage as `Sufficient`, `Partial`, or `Insufficient`. Consistency compares claims on the same point and records `Consistent`, `Conflicting`, or `Not Assessable`. A material conflict caps Support at `Partial`. A warning is required when Support is below `Sufficient` or Consistency is `Conflicting`. The [decision framework](docs/system_design.md) defines the cases in detail.

![Existing MerryQuery retrieval pipeline and the GEARS support checker, stored Query Trace, and instructor review](assets/workflow.svg)

*The diagram shows the order of the local review workflow. The checker takes the student query and ordered retrieval chunks as inputs. Instructors inspect the saved Query Trace alongside the retrieved evidence.*

The local integration stores the query, checker decisions, rationale, warning, and retrieval provenance. Staff open the persisted trace without rerunning retrieval.

[![Instructor Query Trace from a local test with a synthetic document and a redacted identity](assets/query-trace.png)](assets/query-trace.png)

*Historical local integration validation with a synthetic test document and a redacted identity. Open the image for the full-size trace.*

[View retrieved chunk provenance](assets/evidence-chunk.png)

## Evaluation

The checker ran twice on nine frozen synthetic query-and-chunk cases. Expected labels were loaded after both raw outputs were saved. The [per-case results](evaluation/summarized_results.csv) and [methodology](evaluation/methodology.md) document the comparisons.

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

SYN-09 is a pre-registered ambiguous-reference case. Both runs executed it and included it in decision reproducibility, warning agreement, and review. Its frozen `include_in_label_agreement=false` excludes it from the Support and Consistency agreement denominators. Reproducibility compares decision fields and excludes run IDs and timestamps.

The project author reviewed both outputs for each case, including rationale grounding, evidence gaps, and cited chunks. Agreement measures performance on this curated synthetic suite. Production accuracy and student outcomes fall outside the evaluation.

[View the full-size summary of the two frozen synthetic evaluation runs](assets/evaluation-summary.png).

## Quick Start

The public [prototype](prototype/) runs with Python 3.11 or newer and has no third-party dependencies.

Run the standalone CLI on one of the three public fixtures in [`prototype/data/`](prototype/data/). The files in [`examples/`](examples/) pair representative inputs with frozen expectations and recorded outputs. The [evaluation records](evaluation/) document the full nine-case synthetic suite. The three public fixtures provide an executable subset.

```bash
cd prototype
python3 -B -m src.checker \
  --input data/case-sufficient.json \
  --run-id PUBLIC-DEMO-001 \
  --run-timestamp 2026-08-06T08:56:44Z
python3 -B -m unittest -v test_smoke.py
```

## Representative examples

- [Sufficient and consistent](examples/case-sufficient.json). Two chunks establish that MATLAB's `clc` clears the Command Window and preserves workspace variables.
- [Partial and consistent](examples/case-partial.json). Related chunks leave out the rule after a time boundary.
- [Partial and conflicting](examples/case-conflicting.json). Archived and current synthetic policies give incompatible answers about late submissions.

The JSON below shows the recorded conflicting-case output. The [example files](examples/) include full chunks and final outputs. Scores in these examples represent mock retrieval provenance.

```json
{
  "support": "Partial",
  "consistency": "Conflicting",
  "rationale": "SYN-07-C1 and SYN-07-C2 make materially incompatible claims about the same rule, so the retrieved evidence supports only a partial assessment.",
  "warning": "Conflicting evidence requires instructor review; it does not establish that an answer is wrong."
}
```

## Research context, scope, and reuse

### MerryQuery

MerryQuery is an educational AI system developed by the NC State research team. This repository documents my GEARS contribution and contains a standalone prototype, selected evaluation records, and public presentation materials. The production codebase, authentication, and retrieval and generation services belong to the separate MerryQuery system. The integrated trace and UI were validated locally on synthetic inputs. See [limitations](docs/limitations.md) and [NOTICE](NOTICE.md) for evaluation boundaries and reuse terms.

1. B. Tabarsi, A. Basarkar, X. Liu, D. Xu, and T. Barnes, “MerryQuery: A Trustworthy LLM-Powered Tool Providing Personalized Support for Educators and Students,” *AAAI-25* (2025). [doi:10.1609/aaai.v39i28.35372](https://doi.org/10.1609/aaai.v39i28.35372)
2. B. Tabarsi, “Developing LLM-Powered Trustworthy Agents for Personalized Learning Support,” *AAAI-25 Doctoral Consortium* (2025). [doi:10.1609/aaai.v39i28.35228](https://doi.org/10.1609/aaai.v39i28.35228)
3. B. Tabarsi, “MerryQuery in the Loop: How Students Use and Perceive a GenAI-Powered Assistant in an Introductory Programming Course,” *SIGCSE TS 2026* (2026). [doi:10.1145/3770761.3777164](https://doi.org/10.1145/3770761.3777164)

## Acknowledgments

I thank Dr. Dongkuan (DK) Xu for mentorship, Benyamin Tabarsi for technical and research guidance, and the MerryQuery research team for the system context.
