# Standalone Deterministic Prototype

This directory contains the public-safe core of the checker used for the synthetic evaluation baseline. It is student-authored project code and is not MerryQuery production code.

The prototype:

- accepts only strict synthetic JSON inputs;
- uses deterministic query-requirement and claim-comparison rules;
- returns Support, Consistency, rationale, warning, and evidence chunk IDs;
- has no third-party runtime dependencies;
- makes no model, embedding, vector-store, database, network, or MerryQuery API calls.

Three complete synthetic inputs are provided:

- `data/case-sufficient.json` → `Sufficient / Consistent`;
- `data/case-partial.json` → `Partial / Consistent`;
- `data/case-conflicting.json` → `Partial / Conflicting`.

## Run

Python 3.11 or newer is recommended.

```bash
python3 -B -m src.checker \
  --input data/case-sufficient.json \
  --run-id PUBLIC-DEMO-001 \
  --run-timestamp 2026-08-06T08:56:44Z
```

The CLI writes one compact JSON object to standard output.

## Test

```bash
python3 -B -m unittest -v test_smoke.py
```

The smoke test runs all three public inputs and checks their final Support, Consistency, and warning-presence outcomes.

## Files

- `src/checker.py`: CLI, rationale generation, and final warning rule;
- `src/rules.py`: deterministic requirement coverage and claim-comparison logic;
- `src/result_models.py`: strict input and output validation;
- `schemas/`: machine-readable JSON contracts;
- `data/`: three synthetic checker inputs;
- `test_smoke.py`: public regression smoke test.

## Boundary

This subset supports inspection of the decision logic and representative executions. It does not include the private MerryQuery retrieval, generation, persistence, authentication, or instructor-interface implementation. See the repository [`NOTICE.md`](../NOTICE.md) for reuse and ownership terms.
