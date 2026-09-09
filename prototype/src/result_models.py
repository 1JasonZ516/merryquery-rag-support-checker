"""Strict standard-library contract validation for checker inputs and outputs."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from . import PROTOTYPE_VERSION

INPUT_KEYS = {"case_id", "query", "chunks", "synthetic"}
CHUNK_KEYS = {
    "chunk_id",
    "chunk_text",
    "source",
    "rank",
    "retrieval_score",
    "retrieval_score_type",
}
SOURCE_KEYS = {
    "source_id",
    "source_title",
    "page_or_section",
    "version",
    "date",
    "synthetic",
}
OUTPUT_KEYS = {
    "case_id",
    "support",
    "consistency",
    "rationale",
    "warning",
    "evidence_chunk_ids",
    "synthetic",
    "prototype_version",
    "run_id",
    "run_timestamp",
}
SUPPORT_LABELS = {"Sufficient", "Partial", "Insufficient"}
CONSISTENCY_LABELS = {"Consistent", "Conflicting", "Not Assessable"}


class ContractError(ValueError):
    """Raised when a checker payload violates its frozen contract."""


def _require_exact_keys(value: dict[str, Any], allowed: set[str], location: str) -> None:
    actual = set(value)
    missing = allowed - actual
    extra = actual - allowed
    if missing or extra:
        raise ContractError(
            f"{location} keys invalid; missing={sorted(missing)}, extra={sorted(extra)}"
        )


def _nonempty_string(value: Any, location: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{location} must be a non-empty string")
    return value


def validate_checker_input(payload: Any) -> dict[str, Any]:
    """Validate and return a checker input without adding or repairing fields."""

    if not isinstance(payload, dict):
        raise ContractError("checker input must be an object")
    _require_exact_keys(payload, INPUT_KEYS, "input")
    _nonempty_string(payload["case_id"], "input.case_id")
    _nonempty_string(payload["query"], "input.query")
    if payload["synthetic"] is not True:
        raise ContractError("input.synthetic must be true")

    chunks = payload["chunks"]
    if not isinstance(chunks, list) or not chunks:
        raise ContractError("input.chunks must be a non-empty array")
    seen_ids: set[str] = set()
    ranks: list[int] = []
    for index, chunk in enumerate(chunks):
        location = f"input.chunks[{index}]"
        if not isinstance(chunk, dict):
            raise ContractError(f"{location} must be an object")
        _require_exact_keys(chunk, CHUNK_KEYS, location)
        chunk_id = _nonempty_string(chunk["chunk_id"], f"{location}.chunk_id")
        if chunk_id in seen_ids:
            raise ContractError(f"duplicate chunk_id: {chunk_id}")
        seen_ids.add(chunk_id)
        _nonempty_string(chunk["chunk_text"], f"{location}.chunk_text")
        rank = chunk["rank"]
        if isinstance(rank, bool) or not isinstance(rank, int) or rank < 1:
            raise ContractError(f"{location}.rank must be a positive integer")
        ranks.append(rank)

        score = chunk["retrieval_score"]
        if score is not None and (
            isinstance(score, bool) or not isinstance(score, (int, float))
        ):
            raise ContractError(f"{location}.retrieval_score must be a number or null")
        score_type = chunk["retrieval_score_type"]
        if score_type not in {"synthetic", "unavailable"}:
            raise ContractError(
                f"{location}.retrieval_score_type must be synthetic or unavailable"
            )
        if score is None and score_type != "unavailable":
            raise ContractError(
                f"{location} with null score must use retrieval_score_type=unavailable"
            )
        if score is not None and score_type != "synthetic":
            raise ContractError(
                f"{location} with a score must use retrieval_score_type=synthetic"
            )

        source = chunk["source"]
        if not isinstance(source, dict):
            raise ContractError(f"{location}.source must be an object")
        _require_exact_keys(source, SOURCE_KEYS, f"{location}.source")
        _nonempty_string(source["source_id"], f"{location}.source.source_id")
        _nonempty_string(source["source_title"], f"{location}.source.source_title")
        for optional_name in ("page_or_section", "version", "date"):
            optional_value = source[optional_name]
            if optional_value is not None and not isinstance(optional_value, str):
                raise ContractError(
                    f"{location}.source.{optional_name} must be a string or null"
                )
        if source["synthetic"] is not True:
            raise ContractError(f"{location}.source.synthetic must be true")

    if ranks != sorted(ranks) or len(set(ranks)) != len(ranks):
        raise ContractError("chunk ranks must be unique and remain in ascending order")
    return payload


def sentence_count(text: str) -> int:
    """Count terminal sentences for the intentionally short rationale contract."""

    return len(re.findall(r"[.!?](?:\s|$)", text.strip()))


def _parse_iso_timestamp(value: Any) -> None:
    text = _nonempty_string(value, "output.run_timestamp")
    normalized = f"{text[:-1]}+00:00" if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ContractError("output.run_timestamp must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise ContractError("output.run_timestamp must include a timezone")


def validate_checker_output(
    payload: Any, checker_input: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Validate strict shape, labels, rationale, warning derivation, and provenance."""

    if not isinstance(payload, dict):
        raise ContractError("checker output must be an object")
    _require_exact_keys(payload, OUTPUT_KEYS, "output")
    _nonempty_string(payload["case_id"], "output.case_id")
    if payload["support"] not in SUPPORT_LABELS:
        raise ContractError("output.support is invalid")
    if payload["consistency"] not in CONSISTENCY_LABELS:
        raise ContractError("output.consistency is invalid")
    rationale = _nonempty_string(payload["rationale"], "output.rationale")
    if sentence_count(rationale) not in {1, 2}:
        raise ContractError("output.rationale must contain one or two sentences")
    warning = payload["warning"]
    if warning is not None:
        _nonempty_string(warning, "output.warning")
    warning_required = (
        payload["support"] != "Sufficient"
        or payload["consistency"] == "Conflicting"
    )
    if warning_required != (warning is not None):
        raise ContractError("output.warning violates the label-derived warning rule")

    evidence_ids = payload["evidence_chunk_ids"]
    if not isinstance(evidence_ids, list) or any(
        not isinstance(item, str) or not item for item in evidence_ids
    ):
        raise ContractError("output.evidence_chunk_ids must be an array of strings")
    if len(evidence_ids) != len(set(evidence_ids)):
        raise ContractError("output.evidence_chunk_ids must be unique")
    if payload["synthetic"] is not True:
        raise ContractError("output.synthetic must be true")
    if payload["prototype_version"] != PROTOTYPE_VERSION:
        raise ContractError("output.prototype_version is invalid")
    _nonempty_string(payload["run_id"], "output.run_id")
    _parse_iso_timestamp(payload["run_timestamp"])

    if checker_input is not None:
        validate_checker_input(checker_input)
        if payload["case_id"] != checker_input["case_id"]:
            raise ContractError("output.case_id must match input.case_id")
        known_ids = {chunk["chunk_id"] for chunk in checker_input["chunks"]}
        if not set(evidence_ids) <= known_ids:
            raise ContractError("output references an unknown evidence chunk")
        if not any(chunk_id in rationale for chunk_id in known_ids):
            raise ContractError("output.rationale must cite at least one input chunk ID")
    return payload


def decision_projection(payload: dict[str, Any]) -> dict[str, Any]:
    """Return deterministic decision fields, excluding run-specific provenance."""

    return {
        key: payload[key]
        for key in (
            "case_id",
            "support",
            "consistency",
            "rationale",
            "warning",
            "evidence_chunk_ids",
            "synthetic",
            "prototype_version",
        )
    }
