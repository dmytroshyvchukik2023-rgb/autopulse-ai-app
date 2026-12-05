"""Єдине місце перетворення помилок на HTTP-відповіді.

Доменні помилки не знають про HTTP; відповідність кодів задана тут.
Користувач ніколи не бачить stack trace або внутрішнє повідомлення Python.
"""

import logging

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.domain.errors import (
    ClassifierUnavailable,
    DomainError,
    InvalidSymptomDescription,
    KnowledgeBaseUnavailable,
)

logger = logging.getLogger(__name__)

#: Відповідність доменних помилок кодам HTTP.
ERROR_STATUS_MAP: dict[type[DomainError], int] = {
    InvalidSymptomDescription: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ClassifierUnavailable: status.HTTP_503_SERVICE_UNAVAILABLE,
    KnowledgeBaseUnavailable: status.HTTP_503_SERVICE_UNAVAILABLE,
}

DEFAULT_DOMAIN_STATUS = status.HTTP_400_BAD_REQUEST


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": "Помилка валідації вхідних даних",
                "code": "validation_error",
                "errors": jsonable_encoder(exc.errors()),
            },
        )

    @app.exception_handler(DomainError)
    async def domain_handler(request: Request, exc: DomainError):
        http_status = ERROR_STATUS_MAP.get(type(exc), DEFAULT_DOMAIN_STATUS)
        logger.info("Доменна помилка %s: %s", exc.code, exc.message)
        return JSONResponse(
            status_code=http_status,
            content={"detail": exc.message, "code": exc.code},
        )

    @app.exception_handler(Exception)
    async def unexpected_handler(request: Request, exc: Exception):
        logger.exception("Непередбачена помилка під час обробки запиту")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Внутрішня помилка сервера. Спробуйте пізніше.",
                "code": "internal_error",
            },
        )
