import os
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException, WebSocket
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from jose import JWTError
from pydantic import ValidationError
import structlog
from datetime import datetime

from db.init_db import init_database
from core.config import settings
import re

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


timed_rotating_file_handler = {
    "()": "logging.handlers.TimedRotatingFileHandler",
    "filename": str(LOG_DIR / "app.log"),
    "when": "h",
    "interval": 1,
    "backupCount": 168,
    "encoding": "utf-8",
    "utc": True,
}

error_file_handler = {
    "()": "logging.handlers.TimedRotatingFileHandler",
    "filename": str(LOG_DIR / "error.log"),
    "when": "h",
    "interval": 1,
    "backupCount": 168,
    "encoding": "utf-8",
    "utc": True,
}

access_file_handler = {
    "()": "logging.handlers.TimedRotatingFileHandler",
    "filename": str(LOG_DIR / "access.log"),
    "when": "h",
    "interval": 1,
    "backupCount": 168,
    "encoding": "utf-8",
    "utc": True,
}

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logging_config = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": "%(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
            "stream": "ext://sys.stdout",
        },
        "timed_rotating_file": timed_rotating_file_handler,
        "error_file": error_file_handler,
        "access_file": access_file_handler,
    },
    "loggers": {
        "": {
            "handlers": ["console", "timed_rotating_file", "error_file"],
            "level": "INFO",
            "propagate": True,
        },
        "access": {
            "handlers": ["access_file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

import logging
import logging.config
logging.config.dictConfig(logging_config)

logger = structlog.get_logger()


from modules.auth.router import router as auth_router
from modules.users.router import router as users_router
from modules.categories.router import router as categories_router
from modules.products.router import router as products_router
from modules.cart.router import router as cart_router
from modules.wishlist.router import router as wishlist_router
from modules.orders.router import router as orders_router
from modules.payments.router import router as payments_router
from modules.reviews.router import router as reviews_router
from modules.admin.router import router as admin_router, superadmin_router as superadmin_router
from modules.coupons.router import router as coupons_router
from modules.inventory.router import router as inventory_router
from modules.customizations.router import (
    admin_router as customization_admin_router,
    user_router as customization_user_router,
)
# from modules.shipping.router import router as shipping_router
# from modules.taxes.router import router as taxes_router
# from modules.returns.router import router as returns_router
# from modules.engagement.router import router as engagement_router
# from modules.notifications.router import router as notifications_router
# from modules.cms.router import router as cms_router


from middleware.logging_middleware import RequestLoggingMiddleware, RequestIDMiddleware
from middleware.rate_limit_middleware import RateLimitMiddleware
from middleware.session_middleware import SessionMiddleware


from core.exceptions import (
    NotFoundException,
    BadRequestException,
    UnauthorizedException,
    ForbiddenException,
    ConflictException,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Production-Grade E-Commerce Backend API",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # Serve locally stored uploads (avatars, category images, product images, custom designs).
    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=str(upload_root)), name="uploads")

    app.add_middleware(SessionMiddleware)
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    
    if settings.ENVIRONMENT == "production":
        app.add_middleware(RateLimitMiddleware)

    def format_validation_error(exc) -> str:
        e = exc.errors()[0]
        msg = e["msg"]
        loc = e.get("loc", [])

        # Strip Pydantic v2 "Value error, " prefix
        if msg.lower().startswith("value error, "):
            msg = msg[len("value error, "):]

        # Extract the actual field name (last part of loc, skip "body", "query" etc.)
        field = None
        if loc:
            # loc example: ("body", "email") → take last meaningful part
            field = str(loc[-1]) if loc[-1] not in ("body", "query", "path") else None
            if field is None and len(loc) > 1:
                field = str(loc[-2])

        # Append field name to message if it's a generic message
        generic_messages = {"field required", "value is not a valid email address"}
        if field and msg.lower() in generic_messages:
            return f"{field.replace('_', ' ').capitalize()} is required"

        # For all other messages just capitalize
        return f"{field.replace('_', ' ').capitalize()}: {msg.capitalize()}" if field else msg.capitalize()


    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning("Validation error", path=request.url.path, method=request.method)
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "message": "Validation failed",
                "error_code": "VALIDATION_ERROR",
                "error": format_validation_error(exc),
            },
        )


    @app.exception_handler(ValidationError)
    async def pydantic_exception_handler(request: Request, exc: ValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "message": "Validation failed",
                "error_code": "VALIDATION_ERROR",
                "error": format_validation_error(exc),
            },
        )


    @app.exception_handler(NotFoundException)
    async def not_found_handler(request: Request, exc: NotFoundException):
        logger.warning("Resource not found", path=request.url.path)
        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "message": "Resource not found",
                "error_code": "NOT_FOUND",
                "error": exc.detail or "Resource not found",
            },
        )


    @app.exception_handler(BadRequestException)
    async def bad_request_handler(request: Request, exc: BadRequestException):
        logger.warning("Bad request", path=request.url.path)
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Bad request",
                "error_code": "BAD_REQUEST",
                "error": exc.detail or "Bad request",
            },
        )


    @app.exception_handler(UnauthorizedException)
    async def unauthorized_handler(request: Request, exc: UnauthorizedException):
        logger.warning("Unauthorized", path=request.url.path)
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "message": "Unauthorized",
                "error_code": "UNAUTHORIZED",
                "error": exc.detail or "Unauthorized access",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )


    @app.exception_handler(ForbiddenException)
    async def forbidden_handler(request: Request, exc: ForbiddenException):
        logger.warning("Forbidden", path=request.url.path)
        return JSONResponse(
            status_code=403,
            content={
                "success": False,
                "message": "Access forbidden",
                "error_code": "FORBIDDEN",
                "error": exc.detail or "You do not have permission to access this resource",
            },
        )


    @app.exception_handler(ConflictException)
    async def conflict_handler(request: Request, exc: ConflictException):
        logger.warning("Conflict", path=request.url.path)
        return JSONResponse(
            status_code=409,
            content={
                "success": False,
                "message": "Resource conflict",
                "error_code": "CONFLICT",
                "error": exc.detail or "Resource already exists",
            },
        )


    @app.exception_handler(JWTError)
    async def jwt_error_handler(request: Request, exc: JWTError):
        logger.warning("JWT error", path=request.url.path)
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "message": "Authentication failed",
                "error_code": "INVALID_TOKEN",
                "error": "Invalid or expired token",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )


    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
        logger.error("Database error", path=request.url.path, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database error",
                "error_code": "DATABASE_ERROR",
                "error": "A database error occurred, please try again later",
            },
        )


    @app.exception_handler(IntegrityError)
    async def integrity_exception_handler(request: Request, exc: IntegrityError):
        logger.warning("Integrity error", path=request.url.path)
        error_str = str(exc.orig)
        match = re.search(r"Duplicate entry '(.+)' for key '(.+)'", error_str)
        if match:
            value = match.group(1)
            field = match.group(2).split(".")[-1]
            error_msg = f"{field.capitalize()} '{value}' already exists"
        else:
            error_msg = "Duplicate entry detected"

        return JSONResponse(
            status_code=409,
            content={
                "success": False,
                "message": "Resource conflict",
                "error_code": "INTEGRITY_ERROR",
                "error": error_msg,
            },
        )


    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error("Unhandled exception", path=request.url.path, request_id=request_id, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error",
                "error_code": "INTERNAL_ERROR",
                "error": "An unexpected error occurred, please try again later",
            },
        )
    
    HTTP_ERROR_MAP = {
        400: ("BAD_REQUEST", "Bad request"),
        401: ("UNAUTHORIZED", "Unauthorized access"),
        403: ("FORBIDDEN", "You do not have permission to access this resource"),
        404: ("NOT_FOUND", "Resource not found"),
        405: ("METHOD_NOT_ALLOWED", "Method not allowed"),
        408: ("REQUEST_TIMEOUT", "Request timed out"),
        409: ("CONFLICT", "Resource already exists"),
        422: ("VALIDATION_ERROR", "Validation failed"),
        429: ("TOO_MANY_REQUESTS", "Too many requests, please slow down"),
        500: ("INTERNAL_ERROR", "An unexpected error occurred, please try again later"),
        502: ("BAD_GATEWAY", "Bad gateway"),
        503: ("SERVICE_UNAVAILABLE", "Service temporarily unavailable"),
    }

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning(
            "HTTPException",
            path=request.url.path,
            status_code=exc.status_code,
            request_id=request_id,
        )

        error_code, default_error = HTTP_ERROR_MAP.get(
            exc.status_code, ("HTTP_ERROR", "An error occurred")
        )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": default_error,
                "error_code": error_code,
                "error": exc.detail if exc.detail else default_error,
            },
        )




    @app.websocket("/ws/inventory")
    async def websocket_inventory_endpoint(websocket: WebSocket):
        client_host = websocket.client.host if websocket.client else "unknown"
        logger.info("WebSocket connection attempt", path=websocket.url.path, client=client_host)
        try:
            await websocket.accept()
            logger.info("WebSocket connection accepted", path=websocket.url.path, client=client_host)
            while True:
                # Just keep connection open and listen for messages or stay passive
                data = await websocket.receive_text()
        except Exception as e:
            logger.warning("WebSocket connection closed or failed", client=client_host, error=str(e))
    
    @app.get("/health")
    async def health_check():
        return {
            "success": True,
            "message": "Service is healthy",
            "data": {
                "status": "healthy",
                "version": settings.APP_VERSION,
                "environment": settings.ENVIRONMENT,
            },
            "timestamp": datetime.utcnow().isoformat()
        }

    @app.get("/health/ready")
    async def readiness_check():
        try:
            from db.session import engine
            from sqlalchemy import text
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            db_status = "healthy"
        except Exception as e:
            db_status = f"unhealthy: {str(e)}"
        
        return {
            "success": True,
            "message": "Service is ready",
            "data": {
                "status": "ready",
                "version": settings.APP_VERSION,
                "environment": settings.ENVIRONMENT,
                "database": db_status,
            },
            "timestamp": datetime.utcnow().isoformat()
        }

    API_PREFIX = settings.API_PREFIX

    app.include_router(auth_router, prefix=API_PREFIX)
    app.include_router(users_router, prefix=API_PREFIX)
    app.include_router(categories_router, prefix=API_PREFIX)
    app.include_router(products_router, prefix=API_PREFIX)
    app.include_router(cart_router, prefix=API_PREFIX)
    app.include_router(wishlist_router, prefix=API_PREFIX)
    app.include_router(orders_router, prefix=API_PREFIX)
    app.include_router(payments_router, prefix=API_PREFIX)
    app.include_router(reviews_router, prefix=API_PREFIX)
    app.include_router(coupons_router, prefix=API_PREFIX)
    app.include_router(admin_router, prefix=API_PREFIX)
    app.include_router(superadmin_router, prefix=API_PREFIX)
    app.include_router(inventory_router, prefix=API_PREFIX)
    app.include_router(customization_admin_router, prefix=API_PREFIX)
    app.include_router(customization_user_router, prefix=API_PREFIX)
    # app.include_router(shipping_router, prefix=API_PREFIX)
    # app.include_router(taxes_router, prefix=API_PREFIX)
    # app.include_router(returns_router, prefix=API_PREFIX)
    # app.include_router(engagement_router, prefix=API_PREFIX)
    # app.include_router(notifications_router, prefix=API_PREFIX)
    # app.include_router(cms_router, prefix=API_PREFIX)

    
    @app.on_event("startup")
    async def startup_event():
        logger.info(
            "Application starting",
            app_name=settings.APP_NAME,
            environment=settings.ENVIRONMENT,
        )
        
        from sqlalchemy.ext.asyncio import create_async_engine
        from db.base import Base
        from db.seed_data import seed_superadmin
        import modules.users.models
        import modules.auth.models
        import modules.products.models
        import modules.categories.models
        import modules.inventory.models
        import modules.cart.models
        import modules.wishlist.models
        import modules.orders.models
        import modules.payments.models
        import modules.customizations.models
        import modules.reviews.models
        import modules.coupons.models
        # import modules.shipping.models
        # import modules.taxes.models
        # import modules.returns.models
        # import modules.engagement.models
        # import modules.notifications.models
        # import modules.cms.models
        
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await engine.dispose()
        logger.info("Database tables created")
        await seed_superadmin()


    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("Application shutting down")

    return app


app = create_app()
