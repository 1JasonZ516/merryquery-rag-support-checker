# Evaluation Methodology

## Task definition

For each case, the checker receives a synthetic student query and an ordered set of three synthetic retrieved chunks. Each chunk contains text, source metadata, rank, and a mock retrieval score. It returns:

- Support: `Sufficient`, `Partial`, or `Insufficient`;
- Consistency: `Consistent`, `Conflicting`, or `Not Assessable`;
- a one- or two-sentence rationale;
- an optional warning;
- cited evidence chunk identifiers.

The checker does not receive frozen expectations, answer keys, scenario descriptions, or reviewer fields.

## Frozen case design

The version 1.0 package was frozen on July 29, 2026, before the recorded final formal runs. It contains nine cases (`SYN-01` through `SYN-09`) covering:

- directly sufficient and consistent evidence;
- sufficient evidence distributed across different subrequirements;
- a missing time-boundary rule;
- partial evidence mixed with irrelevant content;
- superficial keyword overlap with a missing exact filename;
- completely irrelevant retrieval;
- an archived/current policy conflict;
- context-dependent statements that are compatible rather than conflicting;
- an ambiguous reference that should not be guessed.

The two retained frozen copies are byte-identical and have SHA-256:

```text
ef822648c382d94a69cb7b4bf4dba57bb7aeec17568462a8e43e551391e9e7a7
```

The package’s `actual_runs` arrays remained empty by design; actual outputs were stored separately so the frozen case definitions were not rewritten.

## Final repeated-run procedure

After the generic cross-case contamination and warning-contract corrections, the same checker version (`standalone-mvp-v1.0.0`) and frozen inputs were executed in two separate formal run groups:

- `RUN-GROUP-905`: nine cases, completed, zero failures;
- `RUN-GROUP-906`: nine cases, completed, zero failures.

The formal runner launched a separate checker process for every sanitized case. Both run files were persisted before expected labels were loaded for comparison. The executions made no external API calls and no database writes.

## Agreement definitions

### Decision reproducibility

The two runs are reproducible for a case when these decision fields are exactly equal:

- case identifier;
- Support;
- Consistency;
- rationale;
- warning;
- evidence chunk identifiers;
- synthetic marker;
- prototype version.

Run ID and timestamp are execution provenance and are intentionally excluded. Result: `9/9` cases.

### Support and Consistency agreement

For cases included by the frozen denominator rule, the run label is compared with the frozen expected label. Result for each label: `8/8` in Run 1 and `8/8` in Run 2.

`SYN-09` is the only excluded case. It was pre-registered with `ground_truth_status=AMBIGUOUS` and `include_in_label_agreement=false` because the referent of “it” is undefined. Its outputs still matched the frozen labels, but those matches are not added to the simple Support or Consistency denominators.

### Warning agreement

Warning agreement compares warning presence, not exact wording, with the frozen `warning.required` value. All nine cases, including `SYN-09`, are included. Result: `9/9` in each run.

The final general rule is:

```text
warning required = Support != Sufficient OR Consistency == Conflicting
```

### Execution errors

Both run files contain exactly one record for each of the nine case IDs. All 18 records have a null error field, and all 18 embedded native-output SHA-256 values verify.

## Human review

After the final runs, Tianle Zi (Jason Zi) reviewed both outputs for all nine cases. The review recorded PASS/FAIL outcomes for Support, Consistency, warning, rationale grounding, evidence-gap treatment, and cited chunk identifiers, followed by one final decision per case.

Final result: `9/9 PASS`, with zero unresolved cases.

This is a documented single-reviewer check by the project author. It is not an independent blinded review and does not provide inter-rater agreement.

## Verified aggregate results

| Metric | Result | Denominator treatment |
| --- | ---: | --- |
| Cases | 9 | All synthetic |
| Formal runs | 2 | 9 cases per run |
| Executions | 18 | All records retained |
| Execution errors | 0/18 | All cases included |
| Decision reproducibility | 9/9 | All cases included |
| Support agreement | 8/8 per run | `SYN-09` excluded by frozen rule |
| Consistency agreement | 8/8 per run | `SYN-09` excluded by frozen rule |
| Warning-presence agreement | 9/9 per run | `SYN-09` included |
| Human review | 9/9 PASS | All cases included |

## Interpretation limits

Agreement measures whether this deterministic baseline matched the frozen case expectations; it is not a general accuracy estimate. Nine curated synthetic cases are insufficient for statistical inference, classroom-effect claims, or production reliability claims. Retrieval quality was not independently benchmarked, and the mock scores are not ground-truth evidence-strength labels.
