import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.models import DiagnoseRequest, DiagnoseResponse
from app.ai_classifier import classifier
from app.estimator import estimate_repair

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
)

# CORS middleware allowing all origins for MVP
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Помилка валідації вхідних даних", "errors": jsonable_encoder(exc.errors())},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутрішня помилка сервера. Спробуйте пізніше."},
    )


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "AutoPulse AI"}


@app.post("/diagnose", response_model=DiagnoseResponse, tags=["Diagnostics"])
def diagnose_issue(request: DiagnoseRequest):
    try:
        system, confidence = classifier.predict(request.description)
        response = estimate_repair(request, system, confidence)
        response.request_id = str(uuid.uuid4())
        response.diagnosed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не вдалося опрацювати запит діагностики. Спробуйте змінити опис симптому."
        )
