from pydantic import BaseModel, Field, field_validator


class AnalysisRequest(BaseModel):
    content: str = Field(min_length=1, max_length=8000)

    @field_validator("content")
    @classmethod
    def reject_blank_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Wpis nie może być pusty.")
        return value


class JournalAnalysisResponse(BaseModel):
    sentiment: str
    recommendation: str
    is_crisis: bool = False
    crisis_message: str | None = None
    summary: str = ""
    emotions: list[str] = Field(default_factory=list)
    intensity: int = 5
    stressors: list[str] = Field(default_factory=list)
    protective_factors: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)
    confidence: float = 0.6
    provider_used: str = "heuristic"
    personal_snippet: str | None = None
    exercise_title: str = ""
    exercise_steps: list[str] = Field(default_factory=list)
    reflection_question: str | None = None
    support_message: str = ""
