from fastapi import APIRouter, HTTPException, Request, status

from app.application.use_cases.journal_use_cases import JournalUseCases
from app.core.abuse import get_client_ip
from app.core.config import settings
from app.domain.schemas.entries import AnalysisRequest, JournalAnalysisResponse
from app.infrastructure.ai.ai_service import AIServiceUnavailable


SERVICE_UNAVAILABLE_MESSAGE = "Serwis aktualnie niedostępny, spróbuj później"


router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", status_code=status.HTTP_200_OK, response_model=JournalAnalysisResponse)
async def analyze_entry(payload: AnalysisRequest, request: Request) -> JournalAnalysisResponse:
    peer = request.client.host if request.client else None
    client_ip = get_client_ip(peer, request.headers.get("x-forwarded-for"), settings.trusted_proxy_ips)
    try:
        return await request.app.state.abuse_limiter.analyze(
            client_ip,
            lambda: JournalUseCases().analyze_entry(payload),
        )
    except AIServiceUnavailable:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=SERVICE_UNAVAILABLE_MESSAGE,
            headers={"Retry-After": "30"},
        ) from None
