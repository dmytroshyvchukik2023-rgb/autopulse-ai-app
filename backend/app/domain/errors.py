"""Доменні помилки. Жодних HTTPException — прикладний шар не знає про HTTP."""


class DomainError(Exception):
    """Базова помилка предметної області."""

    code = "domain_error"
    message = "Не вдалося опрацювати запит діагностики."

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)
        if message:
            self.message = message


class InvalidSymptomDescription(DomainError):
    code = "invalid_description"
    message = "Опис симптому занадто короткий або порожній."


class ClassifierUnavailable(DomainError):
    code = "classifier_unavailable"
    message = "Сервіс діагностики тимчасово недоступний. Спробуйте пізніше."


class KnowledgeBaseUnavailable(DomainError):
    code = "knowledge_base_unavailable"
    message = "Довідник ремонтних робіт недоступний. Спробуйте пізніше."
