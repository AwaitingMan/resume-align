from __future__ import annotations

import json
import os
from typing import Any, Dict, Protocol

from app.services.errors import ProviderConfigurationError


class LLMProvider(Protocol):
    def generate_json(self, prompt: str, schema: Dict[str, Any]) -> str:
        ...


class MockLLMProvider:
    """Deterministic provider used for local development and tests."""

    def generate_json(self, prompt: str, schema: Dict[str, Any]) -> str:
        job_description = _extract_job_description(prompt)
        lower_prompt = job_description.lower()
        known_skills = [
            "Python",
            "FastAPI",
            "React",
            "TypeScript",
            "JavaScript",
            "SQL",
            "PostgreSQL",
            "Docker",
            "AWS",
            "CI/CD",
            "Machine Learning",
            "Data Analysis",
            "API",
        ]

        required_skills = []
        preferred_skills = []
        keywords = []
        for skill in known_skills:
            skill_index = lower_prompt.find(skill.lower())
            if skill_index < 0:
                continue
            keywords.append(skill)
            preferred_index = lower_prompt.find("preferred")
            if preferred_index >= 0 and skill_index > preferred_index:
                preferred_skills.append(skill)
            else:
                required_skills.append(skill)

        responsibilities = []
        for verb in ["build", "develop", "design", "implement", "maintain", "collaborate", "optimize"]:
            if verb in lower_prompt:
                responsibilities.append(f"{verb.capitalize()} relevant software systems")

        seniority_signals = [
            signal
            for signal in ["senior", "staff", "principal", "junior", "entry-level", "mid-level"]
            if signal in lower_prompt
        ]

        return json.dumps(
            {
                "required_skills": required_skills or ["Relevant technical skills"],
                "preferred_skills": preferred_skills,
                "responsibilities": responsibilities or ["Communicate project outcomes clearly"],
                "seniority_signals": seniority_signals,
                "keywords": sorted(set(keywords)),
            }
        )


class OpenAIProvider:
    """OpenAI-backed JSON provider. It is only constructed when explicitly configured."""

    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ProviderConfigurationError("OPENAI_API_KEY is required when LLM_PROVIDER=openai.")
        self.api_key = api_key
        self.model = model

    @classmethod
    def from_env(cls) -> "OpenAIProvider":
        return cls(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            model=os.getenv("OPENAI_LLM_MODEL", "gpt-4.1-mini"),
        )

    def generate_json(self, prompt: str, schema: Dict[str, Any]) -> str:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderConfigurationError("Install the openai package to use LLM_PROVIDER=openai.") from exc

        client = OpenAI(api_key=self.api_key)
        response = client.responses.create(
            model=self.model,
            input=prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "jd_analysis",
                    "schema": schema,
                    "strict": False,
                }
            },
        )
        return response.output_text


def build_llm_provider(provider_name: str) -> LLMProvider:
    if provider_name == "openai":
        return OpenAIProvider.from_env()
    return MockLLMProvider()


def _extract_job_description(prompt: str) -> str:
    marker = "Job description:"
    if marker not in prompt:
        return prompt
    return prompt.split(marker, 1)[1]
