"""Роутер діагностики.

Відповідальність роутера обмежена трьома діями: прийняти запит,
викликати сервіс, повернути модель відповіді. Бізнес-логіки тут немає.
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.api.dependencies import get_diagnosis_service
from app.schemas.diagnose import DiagnoseRequest, DiagnoseResponse
from app.services.diagnosis_service import DiagnosisService

router = APIRouter(tags=["Diagnostics"])


@router.post("/diagnose", response_model=DiagnoseResponse)
def diagnose(
    payload: DiagnoseRequest,
    service: DiagnosisService = Depends(get_diagnosis_service),
) -> DiagnoseResponse:
    diagnosis = service.diagnose(payload.to_domain())
    return DiagnoseResponse.from_domain(
        diagnosis,
        request_id=str(uuid.uuid4()),
        diagnosed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
