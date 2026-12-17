import logging

from app.domain.schemas.entries import AnalysisRequest, JournalAnalysisResponse
from app.infrastructure.ai.ai_service import AIAnalysisResponse, AIService, AIServiceUnavailable


logger = logging.getLogger(__name__)


class JournalUseCases:
    async def analyze_entry(self, payload: AnalysisRequest) -> JournalAnalysisResponse:
        analysis = await self._analyze(payload.content)
        return JournalAnalysisResponse(
            sentiment=str(analysis.sentiment),
            recommendation=analysis.recommendation,
            is_crisis=analysis.is_crisis,
            crisis_message=analysis.crisis_message,
            summary=analysis.summary,
            emotions=analysis.emotions,
            intensity=analysis.intensity,
            stressors=analysis.stressors,
            protective_factors=analysis.protective_factors,
            next_steps=analysis.next_steps,
            confidence=analysis.confidence,
            provider_used=analysis.provider_used,
            personal_snippet=analysis.personal_snippet,
            exercise_title=analysis.exercise_title,
            exercise_steps=analysis.exercise_steps,
            reflection_question=analysis.reflection_question,
            support_message=analysis.support_message,
        )

    async def _analyze(self, content: str) -> AIAnalysisResponse:
        try:
            return await AIService().analyze_journal_entry(content)
        except Exception as exc:
            # Keep the request private; never log content or provider error details.
            logger.warning("Analysis failed (%s)", type(exc).__name__)
            raise AIServiceUnavailable from exc
