# System Design

## Scope boundary

The design has two explicitly separated parts.

| Existing MerryQuery context | GEARS project component |
| --- | --- |
| Student query handling | Support / Consistency checker |
| Query embedding and document retrieval | Per-turn checker invocation on final retrieved context |
| Ordered evidence chunks | Stored Query Trace fields |
| RAG answer generation and citations | Course-staff retrieval and instructor review surface |

The private MerryQuery production implementation is not included here. The public [`prototype/`](../prototype/) directory is a standalone deterministic baseline that operates only on synthetic JSON inputs.

## Input contract

The checker accepts:

- a query string;
- ordered retrieved chunks;
- chunk text and a synthetic chunk identifier;
- source title and optional page/section, version, or date;
- rank;
- an optional retrieval score and score type.

The standalone validator rejects undeclared fields, duplicate chunk identifiers, unordered or duplicate ranks, non-synthetic source markers, and invalid score provenance. Expected labels are not part of the checker input.

## Requirement coverage

The deterministic baseline extracts requirements expressed or conventionally implied by the query, including exact filenames, file type and submission location, versions, aggregation dimensions, `NaN` handling, time boundaries, command-use contexts, and direct yes/no propositions.

Coverage requires answer-bearing text. Keyword overlap, high retrieval rank, and mock retrieval score do not establish Support.

Support is assigned in this order:

1. unresolved reference ambiguity → `Insufficient`;
2. all requirements covered → `Sufficient`;
3. all requirements covered but comparable claims conflict → `Partial`;
4. no requirements covered → `Insufficient`;
5. a critical exact filename or version is missing → `Insufficient`;
6. otherwise, some coverage with an important gap → `Partial`.

## Claim comparability

Consistency is evaluated only across claims about the same primary facet—for example, a late-work policy, filename, version, workspace effect, or aggregation dimension.

- compatible claims about the same facet → `Consistent`;
- materially incompatible claims about the same facet → `Conflicting`;
- fewer than two comparable claims, different subrequirements, or query ambiguity → `Not Assessable`.

Conditions are compared before apparent polarity. A recommendation before rerunning a script can coexist with a prohibition inside a submitted function. Conversely, an archived policy and a current policy that make opposite claims remain conflicting in the retrieved set; metadata does not silently remove one claim.

## Rationale and warning

The rationale is constrained to one or two sentences, cites at least one legal input chunk identifier, and describes full coverage, a missing requirement, conflict, ambiguity, or lack of comparability.

The final warning contract is:

```text
warning required = Support != Sufficient OR Consistency == Conflicting
```

This means `Sufficient / Not Assessable` does not produce a warning. Warning language asks for caution, missing detail, clarification, or instructor review without asserting that a generated answer is necessarily wrong.

## Trace model

The local integrated design stored one trace per eligible assistant turn. The instructor surface displayed the query snapshot, checker status and version, labels, rationale, optional warning, retrieval queries, selected chunks, rank, page/section, retrieval mode, score provenance, and exact retrieved text.

The trace read path was staff-facing and loaded the stored record; it did not rerun retrieval when the panel opened. Public screenshots show a synthetic local test only.

## What is publicly runnable

The public prototype contains the strict contract validator, deterministic rule engine, checker CLI, schemas, three complete synthetic inputs, and a smoke test. It has no network, model, database, vector-store, or MerryQuery dependency.
