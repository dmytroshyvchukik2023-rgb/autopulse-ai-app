"""Службовий роутер перевірки доступності."""

from fastapi import APIRouter, Depends

from app.api.dependencies import get_classifier
from app.domain.interfaces import SystemClassifier
from app.schemas.diagnose import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health(classifier: SystemClassifier = Depends(get_classifier)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="AutoPulse AI",
        classifier=getattr(classifier, "name", "unknown"),
    )
