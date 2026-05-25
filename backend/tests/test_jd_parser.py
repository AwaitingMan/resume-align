import json
from typing import Any, Dict, List

import pytest

from app.schemas.common import RequirementCategory
from app.services.errors import JDParseError
from app.services.jd_parser import JDParser


class StaticLLMProvider:
    def __init__(self, responses: List[str]) -> None:
        self.responses = responses
        self.calls = 0

    def generate_json(self, prompt: str, schema: Dict[str, Any]) -> str:
        response = self.responses[min(self.calls, len(self.responses) - 1)]
        self.calls += 1
        return response


def test_jd_parser_validates_mocked_llm_response() -> None:
    provider = StaticLLMProvider(
        [
            json.dumps(
                {
                    "required_skills": ["Python", "FastAPI"],
                    "preferred_skills": ["React"],
                    "responsibilities": ["Build backend APIs"],
                    "seniority_signals": ["senior"],
                    "keywords": ["Python", "FastAPI", "React", "API"],
                }
            )
        ]
    )

    analysis = JDParser(llm_provider=provider).parse("Senior Python API role")

    categories = [requirement.category for requirement in analysis.requirements]
    assert categories == [
        RequirementCategory.required_skill,
        RequirementCategory.required_skill,
        RequirementCategory.preferred_skill,
        RequirementCategory.responsibility,
    ]
    assert analysis.seniority_signals == ["senior"]
    assert analysis.keywords == ["Python", "FastAPI", "React", "API"]
    assert provider.calls == 1


def test_jd_parser_retries_once_after_invalid_json() -> None:
    provider = StaticLLMProvider(
        [
            "{invalid json",
            json.dumps(
                {
                    "required_skills": ["SQL"],
                    "preferred_skills": [],
                    "responsibilities": ["Design reporting queries"],
                    "seniority_signals": [],
                    "keywords": ["SQL"],
                }
            ),
        ]
    )

    analysis = JDParser(llm_provider=provider).parse("SQL role")

    assert provider.calls == 2
    assert analysis.requirements[0].text == "Experience with SQL"


def test_jd_parser_raises_structured_error_after_retry_failure() -> None:
    provider = StaticLLMProvider(["not json", "still not json"])

    with pytest.raises(JDParseError) as error:
        JDParser(llm_provider=provider).parse("Broken provider")

    assert "Unable to parse job description" in error.value.message
    assert "validation_error" in error.value.details

