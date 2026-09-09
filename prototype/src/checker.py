"""Independent deterministic checker CLI for sanitized input JSON only."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import PROTOTYPE_VERSION
from .result_models import (
    ContractError,
    validate_checker_input,
    validate_checker_output,
)
from .rules import RuleAnalysis, analyze, humanize_requirements


def _list_ids(chunk_ids: tuple[str, ...]) -> str:
    if len(chunk_ids) == 1:
        return chunk_ids[0]
    if len(chunk_ids) == 2:
        return f"{chunk_ids[0]} and {chunk_ids[1]}"
    return f"{', '.join(chunk_ids[:-1])}, and {chunk_ids[-1]}"


def build_rationale(analysis: RuleAnalysis) -> str:
    cited = _list_ids(analysis.cited_chunk_ids)
    if analysis.ambiguity:
        return (
            f"{cited} cannot resolve the query's undefined reference, so the "
            "potentially related evidence is not reliable enough to answer it."
        )
    if analysis.consistency == "Conflicting":
        conflict_ids = _list_ids(analysis.conflict_chunk_ids)
        return (
            f"{conflict_ids} make materially incompatible claims about the same "
            "rule, so the retrieved evidence supports only a partial assessment."
        )
    if analysis.support == "Sufficient":
        if analysis.consistency == "Not Assessable":
            return (
                f"{cited} collectively cover all detected query requirements, but "
                "their claims address different subrequirements and are not "
                "comparable for consistency."
            )
        context_note = " in their stated contexts" if analysis.context_compatible else ""
        return (
            f"{cited} cover all detected query requirements and make compatible "
            f"claims{context_note}."
        )
    missing = humanize_requirements(analysis.missing_requirements)
    if analysis.covered_requirements:
        first_sentence = (
            f"{cited} provide some related evidence, but no retrieved chunk covers "
            f"{missing}."
        )
        if analysis.consistency == "Consistent" and analysis.comparable_chunk_ids:
            comparable = _list_ids(analysis.comparable_chunk_ids)
            return (
                f"{first_sentence} The comparable claims in {comparable} are "
                "compatible."
            )
        return first_sentence
    return f"{cited} do not provide {missing} needed by the query."


def derive_warning(
    support: str,
    consistency: str,
    missing_requirements: tuple[str, ...] = (),
    ambiguity: bool = False,
) -> str | None:
    """Derive warning state from labels, then select a short reason message."""

    if support == "Sufficient" and consistency != "Conflicting":
        return None
    if consistency == "Conflicting":
        return (
            "Conflicting evidence requires instructor review; it does not establish "
            "that an answer is wrong."
        )
    if ambiguity:
        return (
            "The query is ambiguous; clarify the referenced item before relying on "
            "this evidence."
        )
    if support != "Sufficient":
        missing = humanize_requirements(missing_requirements)
        return f"Evidence is missing {missing}; do not infer the absent detail."
    return (
        "Consistency cannot be assessed across these claims; this does not establish "
        "that an answer is wrong."
    )


def run_checker(
    checker_input: dict[str, Any],
    run_id: str,
    run_timestamp: str,
) -> dict[str, Any]:
    validated_input = validate_checker_input(checker_input)
    analysis = analyze(validated_input["query"], validated_input["chunks"])
    output = {
        "case_id": validated_input["case_id"],
        "support": analysis.support,
        "consistency": analysis.consistency,
        "rationale": build_rationale(analysis),
        "warning": derive_warning(
            analysis.support,
            analysis.consistency,
            analysis.missing_requirements,
            analysis.ambiguity,
        ),
        "evidence_chunk_ids": list(analysis.evidence_chunk_ids),
        "synthetic": True,
        "prototype_version": PROTOTYPE_VERSION,
        "run_id": run_id,
        "run_timestamp": run_timestamp,
    }
    return validate_checker_output(output, validated_input)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--run-timestamp", default=None)
    args = parser.parse_args()
    try:
        checker_input = json.loads(args.input.read_text(encoding="utf-8"))
        output = run_checker(
            checker_input,
            run_id=args.run_id,
            run_timestamp=args.run_timestamp or utc_now(),
        )
    except (OSError, json.JSONDecodeError, ContractError) as exc:
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}))
        return 2
    print(json.dumps(output, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
