from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import HTTPException

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


def error_response(status_code, detail, error_type=None):
    body = {
        "detail": detail,
        "status_code": status_code,
    }
    if error_type:
        body["error"] = error_type
    return body


async def http_exception_handler(request: Request, exc: "HTTPException") -> JSONResponse:
    from fastapi import HTTPException

    assert isinstance(exc, HTTPException)
    logger.warning(
        "HTTP %s: %s %s -> %s", exc.status_code, request.method, request.url.path, exc.detail
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(exc.status_code, exc.detail),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    logger.warning("Validation error: %s %s -> %s", request.method, request.url.path, exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            exc.errors(),
            error_type="ошибка_валидации",
        ),
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error: %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Ошибка сервера",
            error_type="ошибка_сервера",
        ),
    )
