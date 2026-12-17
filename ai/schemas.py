from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Judgment(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    answer_label: Literal['Correct', 'Incorrect', 'Ungradable']
    reasoning_label: Literal['Correct', 'Incorrect', 'Ungradable']
    misconception_id: str | None
    evidence_quote: str = Field(max_length=3000)
    feedback: str = Field(min_length=1, max_length=1200)


class InvalidOutput(ValueError):
    pass


class CitedJudgment(Judgment):
    cited_passage_ids: list[str] = Field(max_length=6)


def validate_judgment(raw, reasoning, rubric, retrieved_ids=None):
    try:
        schema = Judgment if retrieved_ids is None else CitedJudgment
        result = schema.model_validate_json(raw)
    except ValueError as exc:
        raise InvalidOutput('schema_failure') from exc
    if not result.feedback.strip():
        raise InvalidOutput('empty_feedback')
    if result.evidence_quote and result.evidence_quote not in reasoning:
        raise InvalidOutput('invented_evidence')
    if result.misconception_id is not None:
        if result.misconception_id not in rubric['misconceptions']:
            raise InvalidOutput('unknown_misconception')
        if not result.evidence_quote.strip() or result.reasoning_label != 'Incorrect':
            raise InvalidOutput('unsupported_misconception')
    elif result.evidence_quote:
        raise InvalidOutput('quote_without_misconception')
    if retrieved_ids is not None:
        if len(set(result.cited_passage_ids)) != len(result.cited_passage_ids):
            raise InvalidOutput('duplicate_citation')
        if not set(result.cited_passage_ids) <= set(retrieved_ids):
            raise InvalidOutput('unknown_citation')
        # Require feedback markers and the structured list to agree, not just valid-looking IDs.
        import re
        markers = re.findall(r'\[([^\[\]\n]+)\]', result.feedback)
        if set(markers) != set(result.cited_passage_ids):
            raise InvalidOutput('feedback_citation_mismatch')
    return result
