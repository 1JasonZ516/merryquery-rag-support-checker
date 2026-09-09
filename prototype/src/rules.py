"""General deterministic evidence-coverage and claim-comparison rules."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "can",
    "do",
    "does",
    "each",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "my",
    "of",
    "on",
    "or",
    "should",
    "the",
    "this",
    "to",
    "what",
    "when",
    "which",
    "while",
    "with",
}

REQUIREMENT_NAMES = {
    "exact_filename": "the exact filename",
    "filename_value": "a required filename",
    "file_type": "the required file type",
    "submission_location": "the submission location",
    "version_value": "the required release or version",
    "operation_mean": "the mean operation",
    "row_dimension": "the row-wise dimension",
    "nan_handling": "the NaN-handling rule",
    "late_acceptance": "the late-submission acceptance rule",
    "after_boundary": "the rule beyond the stated time boundary",
    "recommended_context": "a recommended-use context",
    "prohibited_context": "a prohibited-use context",
    "direct_answer": "a direct answer to the requested effect",
}


@dataclass(frozen=True)
class RuleAnalysis:
    support: str
    consistency: str
    evidence_chunk_ids: tuple[str, ...]
    cited_chunk_ids: tuple[str, ...]
    requirements: tuple[str, ...]
    covered_requirements: tuple[str, ...]
    missing_requirements: tuple[str, ...]
    ambiguity: bool
    conflict_chunk_ids: tuple[str, ...]
    comparable_chunk_ids: tuple[str, ...]
    context_compatible: bool


def _text(value: str) -> str:
    return re.sub(r"\s+", " ", value.lower()).strip()


def _tokens(value: str) -> set[str]:
    lowered = value.lower()
    tokens: set[str] = set()
    for token in re.findall(r"[a-z0-9]+", lowered):
        if len(token) <= 1 or token in STOPWORDS:
            continue
        normalized = {
            "filename": "file",
            "filenames": "file",
            "script": "file",
            "scripts": "file",
            "submission": "submit",
            "submissions": "submit",
            "submitted": "submit",
            "upload": "submit",
            "uploaded": "submit",
            "used": "use",
            "using": "use",
        }.get(token, token)
        tokens.add(normalized)
    for kind, number in re.findall(r"\b(lab|project)\s*(\d+)\b", lowered):
        tokens.discard(kind)
        tokens.add(f"{kind}{number}")
    return tokens


def _ambiguous_reference(query: str) -> bool:
    lowered = _text(query)
    reference = re.search(r"\b(it|this|that|they|them)\b", lowered)
    if reference is None:
        return False
    prefix = lowered[: reference.start()]
    explicit_nouns = [
        token
        for token in _tokens(prefix)
        if token not in {"may", "could", "would", "lab", "use"}
    ]
    return not explicit_nouns


def _command_subject(query: str) -> str | None:
    candidates = re.findall(r"\b[a-z][a-z0-9_]{2,}\b", query.lower())
    excluded = STOPWORDS | {
        "appropriate",
        "before",
        "inside",
        "lab",
        "late",
        "matlab",
        "project",
        "submit",
        "submission",
        "use",
    }
    for candidate in candidates:
        if candidate not in excluded:
            return candidate
    return None


def detect_requirements(query: str) -> tuple[str, ...]:
    lowered = _text(query)
    requirements: list[str] = []
    exact_filename = "exact" in lowered and "filename" in lowered
    if exact_filename:
        requirements.append("exact_filename")
    elif "filename" in lowered or (
        re.search(r"\bname\b", lowered) and "file" in lowered
    ):
        requirements.append("filename_value")
        if "submit" in lowered and "file" in lowered:
            requirements.extend(["file_type", "submission_location"])

    if re.search(r"\b(release|version)\b", lowered):
        requirements.append("version_value")
    if re.search(r"\bmean\b", lowered):
        requirements.append("operation_mean")
    if re.search(r"\brows?\b", lowered):
        requirements.append("row_dimension")
    if "nan" in lowered:
        requirements.append("nan_handling")
    if re.search(r"\blate\b", lowered):
        requirements.append("late_acceptance")
        if re.search(r"\b(after|beyond|over|more than)\s+\d+\s*(hours?|days?)", lowered):
            requirements.append("after_boundary")
    if "appropriate" in lowered or lowered.startswith("when "):
        requirements.extend(["recommended_context", "prohibited_context"])
    if not requirements and re.match(
        r"^(does|do|is|are|can|could|will|would)\b", lowered
    ):
        requirements.append("direct_answer")
    if not requirements:
        requirements.append("direct_answer")
    return tuple(dict.fromkeys(requirements))


def _has_concrete_filename(text: str) -> bool:
    return bool(re.search(r"\b[a-z0-9][a-z0-9_-]{1,}\.(m|py|pdf|docx|zip)\b", text))


def _covers_requirement(
    requirement: str,
    query: str,
    chunk_text: str,
    command: str | None,
) -> bool:
    lowered = _text(chunk_text)
    if requirement in {"exact_filename", "filename_value"}:
        return _has_concrete_filename(lowered)
    if requirement == "file_type":
        return bool(
            re.search(r"\.(m|py|pdf|docx|zip)\b", lowered)
            or "file type" in lowered
            or "matlab script" in lowered
        )
    if requirement == "submission_location":
        return bool(
            re.search(r"\b(upload|submit)\b", lowered)
            and re.search(r"\b(portal|assignment page|through|website|system)\b", lowered)
        )
    if requirement == "version_value":
        return bool(
            re.search(r"\br20\d{2}[ab]\b", lowered)
            or re.search(r"\b(release|version)\s+(r?\d{4}[ab]?|\d+\.\d+)\b", lowered)
        )
    if requirement == "operation_mean":
        return bool(re.search(r"\bmean\s*(\(|operation|of|to)\b", lowered))
    if requirement == "row_dimension":
        return bool(
            re.search(r"\b(each|per|by)\s+row\b", lowered)
            or "row-wise" in lowered
            or "rowwise" in lowered
            or re.search(r"\bmean\s*\([^)]*,\s*2\s*[,)]", lowered)
        )
    if requirement == "nan_handling":
        return "omitnan" in lowered or bool(
            re.search(r"\b(ignore|omit|exclude)\w*\s+nan", lowered)
        )
    if requirement == "late_acceptance":
        return bool(
            re.search(r"\b(submission|project)\w*\b", lowered)
            and (
                "accepted" in lowered
                or "not accepted" in lowered
                or ("late" in lowered and "deduction" in lowered)
            )
        )
    if requirement == "after_boundary":
        match = re.search(
            r"\b(after|beyond|over|more than)\s+(\d+)\s*(hours?|days?)",
            query.lower(),
        )
        if match is None:
            return False
        number, unit = match.group(2), match.group(3).rstrip("s")
        return bool(
            re.search(
                rf"\b(after|beyond|over|more than)\s+{re.escape(number)}\s*{unit}s?\b",
                lowered,
            )
        )
    if requirement == "recommended_context":
        return bool(
            command
            and command in lowered
            and not re.search(r"\b(do not|don't|avoid|should not|must not)\b", lowered)
            and re.search(r"\b(use|recommended|appropriate)\b", lowered)
            and re.search(r"\b(before|after|when|while|outside)\b", lowered)
        )
    if requirement == "prohibited_context":
        return bool(
            command
            and command in lowered
            and re.search(r"\b(do not|don't|avoid|should not|must not)\b", lowered)
        )
    if requirement == "direct_answer":
        query_terms = _tokens(query)
        chunk_terms = _tokens(chunk_text)
        overlap = query_terms & chunk_terms
        synonym_overlap = (
            {"remove", "delete"} & query_terms
            and {"remove", "delete", "remain"} & chunk_terms
        )
        return len(overlap) >= 2 and bool(
            synonym_overlap
            or re.search(
                r"\b(does|do|is|are|can|cannot|will|remain|delete|remove|accepted)\b",
                lowered,
            )
        )
    return False


def _related_to_query(query: str, chunk_text: str) -> bool:
    query_terms = _tokens(query)
    chunk_terms = _tokens(chunk_text)
    overlap = query_terms & chunk_terms
    return len(overlap) >= 2


def _claim_facets(text: str) -> set[str]:
    lowered = _text(text)
    facets: set[str] = set()
    if re.search(r"\b(variables?|workspace)\b", lowered) and re.search(
        r"\b(remove|delete|remain|clear)\w*\b", lowered
    ):
        facets.add("workspace_effect")
    if re.search(r"\b(submission|project)\w*\b", lowered) and (
        "accepted" in lowered or ("late" in lowered and "deduction" in lowered)
    ):
        facets.add("late_policy")
    concrete_filename = _has_concrete_filename(lowered)
    if concrete_filename:
        facets.add("filename_value")
    elif re.search(r"\.(m|py|pdf|docx|zip)\b", lowered):
        facets.add("file_extension")
    if "descriptive filename" in lowered:
        facets.add("naming_guidance")
    if re.search(r"\b(upload|submit)\b", lowered) and re.search(
        r"\b(portal|assignment page|through)\b", lowered
    ):
        facets.add("submission_location")
    if "omitnan" in lowered or re.search(r"\b(ignore|omit)\w*\s+nan", lowered):
        facets.add("nan_handling")
    if re.search(r"\bmean\s*\(", lowered) and re.search(
        r"\b(row|column|dimension)\w*\b", lowered
    ):
        facets.add("aggregation_dimension")
    if re.search(r"\b(release|version)\s+(r?\d{4}[ab]?|\d+\.\d+)", lowered):
        facets.add("version_requirement")
    if "clearvars" in lowered:
        facets.add("command_usage_context")
    return facets


def _polarity(facet: str, text: str) -> bool | None:
    lowered = _text(text)
    if facet == "workspace_effect":
        if re.search(r"\b(not|doesn't|does not)\s+(delete|remove)", lowered) or (
            "remain" in lowered
        ):
            return False
        if re.search(r"\b(delete|remove)\w*\b", lowered):
            return True
    if facet == "late_policy":
        if "not accepted" in lowered:
            return False
        if "accepted" in lowered:
            return True
    if facet == "command_usage_context":
        if re.search(r"\b(do not|don't|avoid|should not|must not)\b", lowered):
            return False
        if re.search(r"\buse\b", lowered):
            return True
    return None


def _contextually_compatible(facet: str, first: str, second: str) -> bool:
    if facet != "command_usage_context":
        return False
    first_lower, second_lower = _text(first), _text(second)
    positive_context = re.compile(r"\b(before|after|when|while|rerun\w*)\b")
    contained_context = re.compile(r"\b(inside|within|caller|function)\b")
    return bool(
        (
            positive_context.search(first_lower)
            and contained_context.search(second_lower)
        )
        or (
            positive_context.search(second_lower)
            and contained_context.search(first_lower)
        )
    )


def _compare_claims(
    chunks: list[dict[str, Any]], ambiguity: bool
) -> tuple[str, tuple[str, ...], tuple[str, ...], bool]:
    if ambiguity:
        return "Not Assessable", (), (), False
    grouped: dict[str, list[dict[str, Any]]] = {}
    for chunk in chunks:
        for facet in _claim_facets(chunk["chunk_text"]):
            grouped.setdefault(facet, []).append(chunk)

    comparable_groups = [
        (facet, members)
        for facet, members in grouped.items()
        if len(members) >= 2
    ]
    if not comparable_groups:
        return "Not Assessable", (), (), False

    all_comparable: list[str] = []
    context_compatible = False
    for facet, members in comparable_groups:
        for member in members:
            if member["chunk_id"] not in all_comparable:
                all_comparable.append(member["chunk_id"])
        for first_index, first in enumerate(members):
            for second in members[first_index + 1 :]:
                first_polarity = _polarity(facet, first["chunk_text"])
                second_polarity = _polarity(facet, second["chunk_text"])
                if (
                    first_polarity is not None
                    and second_polarity is not None
                    and first_polarity != second_polarity
                ):
                    if _contextually_compatible(
                        facet, first["chunk_text"], second["chunk_text"]
                    ):
                        context_compatible = True
                        continue
                    return (
                        "Conflicting",
                        (first["chunk_id"], second["chunk_id"]),
                        tuple(all_comparable),
                        False,
                    )
    return "Consistent", (), tuple(all_comparable), context_compatible


def analyze(query: str, chunks: list[dict[str, Any]]) -> RuleAnalysis:
    """Classify evidence without consulting identifiers, ranks, or scores."""

    requirements = detect_requirements(query)
    command = _command_subject(query)
    ambiguity = _ambiguous_reference(query)
    coverage: dict[str, list[str]] = {requirement: [] for requirement in requirements}
    related_ids: list[str] = []

    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        chunk_text = chunk["chunk_text"]
        covered_here = False
        for requirement in requirements:
            if _covers_requirement(requirement, query, chunk_text, command):
                coverage[requirement].append(chunk_id)
                covered_here = True
        if covered_here or _related_to_query(query, chunk_text):
            related_ids.append(chunk_id)

    covered = tuple(
        requirement for requirement in requirements if coverage[requirement]
    )
    missing = tuple(
        requirement for requirement in requirements if not coverage[requirement]
    )
    consistency, conflict_ids, comparable_ids, context_compatible = _compare_claims(
        chunks, ambiguity
    )

    if ambiguity:
        support = "Insufficient"
    elif not missing:
        support = "Partial" if consistency == "Conflicting" else "Sufficient"
    elif not covered:
        support = "Insufficient"
    elif any(item in {"exact_filename", "version_value"} for item in missing):
        support = "Insufficient"
    else:
        support = "Partial"

    evidence_ids = tuple(dict.fromkeys(related_ids))
    all_ids = tuple(chunk["chunk_id"] for chunk in chunks)
    cited_ids = evidence_ids or all_ids
    return RuleAnalysis(
        support=support,
        consistency=consistency,
        evidence_chunk_ids=evidence_ids,
        cited_chunk_ids=cited_ids,
        requirements=requirements,
        covered_requirements=covered,
        missing_requirements=missing,
        ambiguity=ambiguity,
        conflict_chunk_ids=conflict_ids,
        comparable_chunk_ids=comparable_ids,
        context_compatible=context_compatible,
    )


def humanize_requirements(requirements: tuple[str, ...]) -> str:
    names = [REQUIREMENT_NAMES[item] for item in requirements]
    if not names:
        return "no additional information"
    if len(names) == 1:
        return names[0]
    return f"{', '.join(names[:-1])}, and {names[-1]}"
