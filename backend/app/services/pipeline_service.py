from __future__ import annotations

from app.config import settings
from app.schemas.report import AnalysisReport
from app.services.embedding_service import build_embedding_provider
from app.services.hallucination_checker import HallucinationChecker
from app.services.hallucination_provider import build_hallucination_provider
from app.services.jd_parser import JDParser
from app.services.llm_service import build_llm_provider
from app.services.matching_service import MatchingService
from app.services.resume_parser import ResumeParser
from app.services.rewrite_provider import build_rewrite_provider
from app.services.rewrite_service import RewriteService
from app.services.scoring_service import ScoringService
from app.storage.vector_store import InMemoryVectorStore
from app.utils.ids import new_id


class PipelineService:
    def __init__(self) -> None:
        llm_provider = build_llm_provider(settings.llm_provider)
        embedding_provider = build_embedding_provider(settings.embedding_provider)
        rewrite_provider = build_rewrite_provider(settings.rewrite_provider, llm_provider)
        hallucination_provider = build_hallucination_provider(settings.hallucination_provider, llm_provider)
        vector_store = InMemoryVectorStore()
        self.resume_parser = ResumeParser()
        self.jd_parser = JDParser(llm_provider=llm_provider)
        self.matching_service = MatchingService(
            embedding_provider=embedding_provider,
            vector_store=vector_store,
            thresholds=settings.match_thresholds,
            top_k=settings.top_k,
            enable_keyword_fallback=settings.enable_keyword_fallback,
        )
        self.scoring_service = ScoringService()
        self.rewrite_service = RewriteService(
            rewrite_provider=rewrite_provider,
            max_suggestions=settings.max_rewrite_suggestions,
        )
        self.hallucination_checker = HallucinationChecker(hallucination_provider=hallucination_provider)

    def analyze(self, resume_text: str, job_description: str) -> AnalysisReport:
        analysis_id = new_id("analysis")
        resume_chunks = self.resume_parser.parse(resume_text)
        jd_analysis = self.jd_parser.parse(job_description)
        matches = self.matching_service.match(jd_analysis.requirements, resume_chunks)
        overall_score, component_scores, missing_requirements = self.scoring_service.score(
            jd_analysis.requirements,
            matches,
        )
        rewrite_suggestions = self.rewrite_service.generate(
            resume_chunks,
            jd_analysis.requirements,
            matches,
        )
        checked_suggestions = self.hallucination_checker.check(rewrite_suggestions)

        return AnalysisReport(
            analysis_id=analysis_id,
            overall_score=overall_score,
            component_scores=component_scores,
            required_skill_coverage=component_scores.required_skill_coverage,
            preferred_skill_coverage=component_scores.preferred_skill_coverage,
            evidence_strength=component_scores.evidence_strength,
            responsibility_coverage=component_scores.responsibility_coverage,
            missing_requirements=missing_requirements,
            seniority_signals=jd_analysis.seniority_signals,
            job_keywords=jd_analysis.keywords,
            job_requirements=jd_analysis.requirements,
            resume_chunks=resume_chunks,
            matches=matches,
            rewrite_suggestions=checked_suggestions,
        )
