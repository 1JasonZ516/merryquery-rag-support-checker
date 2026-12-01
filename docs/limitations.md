# Limitations and Future Directions

## What the project establishes

The project establishes that a bounded evidence-audit workflow was implemented, that its final deterministic decisions reproduced across two runs of a frozen nine-case synthetic suite, and that the Query Trace concept was exercised in a local development environment using synthetic test material.

## What it does not establish

It does not establish production accuracy, statistical significance, broad domain generalization, improved learning outcomes, or guaranteed answer correctness. The checker is an instructor aid, not a substitute for instructor judgment.

## Evaluation limitations

- The evaluation contains nine curated synthetic cases and 18 total executions.
- Scenario diversity is limited to a small set of requirement-coverage, ambiguity, contextual-compatibility, and conflict patterns.
- The deterministic baseline was designed around these rule families; performance on open-ended language is unknown.
- Human review was completed by a single reviewer who was also the project author. There is no independent inter-rater agreement measure.
- `SYN-09` was pre-registered as ambiguous and excluded only from Support and Consistency agreement denominators. This reduces those denominators to eight cases per run.

## Data limitations

Only synthetic queries, evidence, source metadata, and retrieval scores are published. Mock retrieval scores are provenance values and are not ground truth for evidence quality. No real student data or private course material is included.

## Integration limitations

Local integration and browser checks do not constitute a production deployment. The public repository omits the private MerryQuery backend, frontend, authentication, persistence, deployment, and model-service configuration. The included prototype therefore cannot reproduce the complete integrated RAG path.

## Method limitations

- Support depends on the quality and completeness of the retrieved set.
- Consistency requires comparable claims; distributed evidence about different subrequirements can be sufficient while remaining `Not Assessable` for consistency.
- Rule-based requirement extraction can miss paraphrases, implicit conditions, or unfamiliar domains.
- Source freshness metadata can inform review but does not itself resolve conflicting retrieved claims.
- The checker audits evidence, not the generated answer’s reasoning or factual correctness.

## Reproducibility limitations

The public artifacts permit inspection of the final rules, representative synthetic inputs, summarized comparisons, and methodology. Raw internal execution logs, private source history, environment configuration, and the production MerryQuery stack are intentionally excluded. Exact end-to-end local integration reproduction would require those restricted components.

## Future directions

Appropriate next steps include independent instructor review, a larger and more diverse case set, explicit testing of retrieval failure modes, evaluation across multiple courses and document types, and comparison between deterministic and model-assisted judgment under a clearly defined privacy protocol.

## Prototype maintenance

Two code-level items remain for a future release: an unreachable warning fallback and plural wording in the rationale for some single-chunk cases. The current implementation and frozen outputs are preserved. A later change should add focused regression tests and identify the prototype version used for any new results.
