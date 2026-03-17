from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from jose import JWTError, ExpiredSignatureError
from pydantic import ValidationError
import structlog
import traceback

from core.exceptions import (
    NotFoundException,
    BadRequestException,
    UnauthorizedException,
    ForbiddenException,
    ConflictException,
)

logger = structlog.get_logger()


class ExceptionHandler:
    """Global exception handler for the application"""

    @staticmethod
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle Pydantic validation errors"""
        errors = []
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            errors.append({
                "field": field,
                "message": error["msg"],
                "type": error["type"],
            })

        logger.warning(
            "Validation error",
            path=request.url.path,
            method=request.method,
            errors=errors,
        )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "message": "Validation error",
                "error_code": "VALIDATION_ERROR",
                "errors": errors,
            },
        )

    @staticmethod
    async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
        """Handle Pydantic model validation errors"""
        errors = []
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            errors.append({
                "field": field,
                "message": error["msg"],
                "type": error["type"],
            })

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "message": "Validation error",
                "error_code": "VALIDATION_ERROR",
                "errors": errors,
            },
        )

    @staticmethod
    async def not_found_exception_handler(request: Request, exc: NotFoundException):
        """Handle NotFoundException"""
        logger.warning(
            "Resource not found",
            path=request.url.path,
            detail=exc.detail,
        )

        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "success": False,
                "message": exc.detail,
                "error_code": "NOT_FOUND",
            },
        )

    @staticmethod
    async def bad_request_exception_handler(request: Request, exc: BadRequestException):
        """Handle BadRequestException"""
        logger.warning(
            "Bad request",
            path=request.url.path,
            detail=exc.detail,
        )

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "message": exc.detail,
                "error_code": "BAD_REQUEST",
            },
        )

    @staticmethod
    async def unauthorized_exception_handler(request: Request, exc: UnauthorizedException):
        """Handle UnauthorizedException"""
        logger.warning(
            "Unauthorized access",
            path=request.url.path,
            detail=exc.detail,
        )

        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "success": False,
                "message": exc.detail,
                "error_code": "UNAUTHORIZED",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    @staticmethod
    async def forbidden_exception_handler(request: Request, exc: ForbiddenException):
        """Handle ForbiddenException"""
        logger.warning(
            "Forbidden access",
            path=request.url.path,
            detail=exc.detail,
        )

        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "success": False,
                "message": exc.detail,
                "error_code": "FORBIDDEN",
            },
        )

    @staticmethod
    async def conflict_exception_handler(request: Request, exc: ConflictException):
        """Handle ConflictException"""
        logger.warning(
            "Resource conflict",
            path=request.url.path,
            detail=exc.detail,
        )

        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "success": False,
                "message": exc.detail,
                "error_code": "CONFLICT",
            },
        )

    @staticmethod
    async def jwt_exception_handler(request: Request, exc: JWTError):
        """Handle JWT errors"""
        logger.warning(
            "JWT error",
            path=request.url.path,
            error=str(exc),
        )

        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "success": False,
                "message": "Invalid or expired token",
                "error_code": "INVALID_TOKEN",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    @staticmethod
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
        """Handle SQLAlchemy database errors"""
        logger.error(
            "Database error",
            path=request.url.path,
            error=str(exc),
            exc_info=True,
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "Database error occurred",
                "error_code": "DATABASE_ERROR",
            },
        )

    @staticmethod
    async def integrity_exception_handler(request: Request, exc: IntegrityError):
        """Handle database integrity errors (duplicate key, etc.)"""
        logger.warning(
            "Integrity error",
            path=request.url.path,
            error=str(exc),
        )

        error_message = str(exc.orig) if hasattr(exc, 'orig') else str(exc)

        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "success": False,
                "message": "Data integrity error",
                "error_code": "INTEGRITY_ERROR",
                "detail": error_message,
            },
        )

    @staticmethod
    async def generic_exception_handler(request: Request, exc: Exception):
        """Handle all unhandled exceptions"""
        # Get request ID if available
        request_id = getattr(request.state, 'request_id', 'unknown')

        # Log the error with full traceback
        logger.error(
            "Unhandled exception",
            path=request.url.path,
            method=request.method,
            request_id=request_id,
            error=str(exc),
            exc_info=traceback.format_exc(),
        )

        # Return a generic error response
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "An internal server error occurred",
                "error_code": "INTERNAL_ERROR",
                "request_id": request_id,
            },
        )


exception_handler = ExceptionHandler()
