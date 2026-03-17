from typing import Any, Generic, TypeVar, Optional
from pydantic import BaseModel
from datetime import datetime


T = TypeVar('T')


class ApiResponse(BaseModel, Generic[T]):
    """Standard API response wrapper"""
    success: bool = True
    message: str = "Success"
    data: Optional[T] = None
    error_code: Optional[str] = None
    timestamp: datetime = datetime.utcnow()

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Operation successful",
                "data": {},
                "error_code": None,
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    message: str
    error_code: str
    status: int
    details: Optional[dict] = None
    timestamp: datetime = datetime.utcnow()

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "message": "An error occurred",
                "error_code": "ERROR_CODE",
                "status": "200",
                "details": {},
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }


class PaginationMeta(BaseModel):
    """Pagination metadata"""
    page: int
    page_size: int
    total: int
    total_pages: int
    has_next: bool
    has_prev: bool


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated response"""
    success: bool = True
    message: str = "Data retrieved successfully"
    data: list[T]
    pagination: PaginationMeta
    timestamp: datetime = datetime.utcnow()

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Data retrieved successfully",
                "data": [],
                "pagination": {
                    "page": 1,
                    "page_size": 20,
                    "total": 100,
                    "total_pages": 5,
                    "has_next": True,
                    "has_prev": False
                },
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }


def success_response(
    data: Any = None,
    message: str = "Success",
    status_code: int = 200
) -> dict:
    """Create a success response"""
    return {
        "success": True,
        "message": message,
        "data": data,
        "error_code": None,
        "timestamp": datetime.utcnow().isoformat()
    }


# def error_response(
#     message: str,
#     error_code: str,
#     details: dict | None = None,
#     status_code: int = 400
# ) -> dict:
#     """Create an error response"""
#     return {
#         "success": False,
#         "message": message,
#         "error_code": error_code,
#         "details": details,
#         "timestamp": datetime.utcnow().isoformat()
#     }


def paginated_response(
    items: list,
    page: int,
    page_size: int,
    total: int,
    message: str = "Data retrieved successfully"
) -> dict:
    """Create a paginated response"""
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    
    return {
        "success": True,
        "message": message,
        "data": items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        },
        "timestamp": datetime.utcnow().isoformat()
    }


def created_response(
    data: Any = None,
    message: str = "Resource created successfully"
) -> dict:
    """Create a created (201) response"""
    return {
        "success": True,
        "message": message,
        "data": data,
        "error_code": None,
        "timestamp": datetime.utcnow().isoformat()
    }


def deleted_response(
    message: str = "Resource deleted successfully"
) -> dict:
    """Create a deleted (204) response"""
    return {
        "success": True,
        "message": message,
        "data": None,
        "error_code": None,
        "timestamp": datetime.utcnow().isoformat()
    }


def not_found_response(
    message: str = "Resource not found",
    error_code: str = "NOT_FOUND"
) -> dict:
    """Create a not found (404) response"""
    return {
        "success": False,
        "message": message,
        "error_code": error_code,
        "details": None,
        "timestamp": datetime.utcnow().isoformat()
    }


def unauthorized_response(
    message: str = "Unauthorized access",
    error_code: str = "UNAUTHORIZED"
) -> dict:
    """Create an unauthorized (401) response"""
    return {
        "success": False,
        "message": message,
        "error_code": error_code,
        "details": None,
        "timestamp": datetime.utcnow().isoformat()
    }


def forbidden_response(
    message: str = "Access forbidden",
    error_code: str = "FORBIDDEN"
) -> dict:
    """Create a forbidden (403) response"""
    return {
        "success": False,
        "message": message,
        "error_code": error_code,
        "details": None,
        "timestamp": datetime.utcnow().isoformat()
    }


def validation_error_response(
    errors: list,
    message: str = "Validation error"
) -> dict:
    """Create a validation error (422) response"""
    return {
        "success": False,
        "message": message,
        "error_code": "VALIDATION_ERROR",
        "details": {"errors": errors},
        "timestamp": datetime.utcnow().isoformat()
    }


def conflict_response(
    message: str = "Resource conflict",
    error_code: str = "CONFLICT",
    details: dict = None
) -> dict:
    """Create a conflict (409) response"""
    return {
        "success": False,
        "message": message,
        "error_code": error_code,
        "details": details,
        "timestamp": datetime.utcnow().isoformat()
    }
