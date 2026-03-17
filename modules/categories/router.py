from __future__ import annotations

from fastapi import APIRouter, Depends, Query, File, UploadFile, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.categories.service import CategoryService
from modules.categories.schemas import CategoryCreate, CategoryUpdate, CategoryOut, CategoryTree, CategoryParent, CategoryChild
from dependencies import get_current_superadmin
from core.responses import ApiResponse, PaginatedResponse, PaginationMeta
from core.config import settings
from slugify import slugify
import csv
import io
import math
from pathlib import Path
import pandas as pd

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("/", response_model=ApiResponse[list[CategoryOut]])
async def get_categories(db: AsyncSession = Depends(get_db)):
    categories = await CategoryService(db).get_all_categories()
    return ApiResponse(
        success=True,
        data=[CategoryOut.model_validate(data) for data in categories],
        message="Categories retrieved successfully"
    )


@router.get("/tree", response_model=PaginatedResponse[CategoryTree])
async def get_category_tree(
    db: AsyncSession = Depends(get_db),
    search: str | None = Query(None, description="Search category name"),
    page: int = Query(1, ge=1),
    page_size: int = Query(5, ge=1, le=100)
):
    
    tree = await CategoryService(db).get_category_tree(search=search)

    data = [CategoryTree.model_validate(cat) for cat in tree]

    total = len(data)
    total_pages = (total + page_size - 1) // page_size

    start = (page - 1) * page_size
    end = start + page_size
    paginated_data = data[start:end]

    return PaginatedResponse(
        success=True,
        message="Category tree retrieved successfully",
        data=paginated_data,
        pagination=PaginationMeta(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )
    )

@router.post("/", response_model=ApiResponse[CategoryOut])
async def create_category(
    payload: CategoryCreate,
    current_user=Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db)
):
    category = await CategoryService(db).create_category(payload)
    return ApiResponse(
        success=True,
        message="Category created successfully",
        data=CategoryOut.model_validate(category)
    )


@router.put("/{category_id}", response_model=ApiResponse[CategoryOut])
async def update_category(
    category_id: int,
    payload: CategoryUpdate,
    current_user=Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db)
):
    category = await CategoryService(db).update_category(category_id, payload)
    return ApiResponse(
        success=True,
        data=CategoryOut.model_validate(category),
        message="Category updated successfully"
    )


@router.delete("/{category_id}", response_model=ApiResponse)
async def delete_category(
    category_id: int,
    current_user=Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db)
):
    await CategoryService(db).delete_category(category_id)
    return ApiResponse(message="Category deleted successfully", success=True, data=None)


@router.get("/parent-category", response_model=PaginatedResponse[CategoryParent])
async def parent_category_list(
    db: AsyncSession = Depends(get_db),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user=Depends(get_current_superadmin)
):

    categories = await CategoryService(db).get_parent_categories(search=search)

    data = [CategoryParent.model_validate(cat) for cat in categories]

    total = len(data)
    total_pages = (total + page_size - 1) // page_size

    start = (page - 1) * page_size
    end = start + page_size
    paginated_data = data[start:end]

    return PaginatedResponse(
        success=True,
        message="Parent categories retrieved successfully",
        data=paginated_data,
        pagination=PaginationMeta(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )
    )


@router.get("/child-category", response_model=PaginatedResponse[CategoryChild])
async def child_category_list(
    db: AsyncSession = Depends(get_db),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user=Depends(get_current_superadmin)
):

    categories = await CategoryService(db).get_child_categories(search=search)

    data = [CategoryChild.model_validate(cat) for cat in categories]

    total = len(data)
    total_pages = (total + page_size - 1) // page_size

    start = (page - 1) * page_size
    end = start + page_size
    paginated_data = data[start:end]

    return PaginatedResponse(
        success=True,
        message="Child categories retrieved successfully",
        data=paginated_data,
        pagination=PaginationMeta(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )
    )

@router.get("/{slug}", response_model=ApiResponse[CategoryOut])
async def get_category(slug: str, db: AsyncSession = Depends(get_db)):
    category = await CategoryService(db).get_category_by_slug(slug)
    return ApiResponse(
        success=True,
        data=CategoryOut.model_validate(category),
        message="Category retrieved successfully",
    )


_KEY_ALIASES: dict[str, str] = {
    "category_name": "name",
    "parent": "parent_id",
    "parentid": "parent_id",
    "image": "image_url",
    "imageurl": "image_url",
    "sortorder": "sort_order",
    "active": "is_active",
}


def _normalize_key(key: object) -> str:
    raw = str(key).strip().lower().replace(" ", "_")
    raw = raw.replace("-", "_")
    return _KEY_ALIASES.get(raw, raw)


def _is_blank(value: object) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except Exception:
        pass
    if isinstance(value, str) and value.strip() == "":
        return True
    if isinstance(value, str) and value.strip().lower() in {"none", "null", "nan"}:
        return True
    return False


def _parse_optional_int(value: object, *, field_name: str) -> int | None:
    if _is_blank(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isnan(value):
            return None
        if not value.is_integer():
            raise ValueError(f"{field_name} must be an integer")
        return int(value)

    text = str(value).strip()
    try:
        parsed_float = float(text)
    except ValueError as e:
        raise ValueError(f"{field_name} must be an integer") from e

    if not parsed_float.is_integer():
        raise ValueError(f"{field_name} must be an integer")
    return int(parsed_float)


def _parse_optional_bool(value: object, *, field_name: str, default: bool = True) -> bool:
    if _is_blank(value):
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value != 0
    if isinstance(value, float):
        if math.isnan(value):
            return default
        return int(value) != 0

    text = str(value).strip().lower()
    if text in {"true", "t", "yes", "y", "1", "active"}:
        return True
    if text in {"false", "f", "no", "n", "0", "inactive"}:
        return False

    raise ValueError(f"{field_name} must be a boolean")


def _parse_optional_str(value: object) -> str | None:
    if _is_blank(value):
        return None
    return str(value).strip()


async def _generate_unique_slug(service: CategoryService, base_slug: str) -> str:
    slug = base_slug
    original_slug = slug
    counter = 1
    while await service.repo.get_by_slug(slug):
        slug = f"{original_slug}-{counter}"
        counter += 1
    return slug


def _detect_file_extension(filename: str | None) -> str | None:
    if not filename:
        return None
    return Path(filename).suffix.lower() or None


def _parse_csv_bytes(contents: bytes) -> list[dict]:
    text = contents.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    return list(reader)


def _parse_excel_bytes(contents: bytes) -> list[dict]:
    df = pd.read_excel(io.BytesIO(contents))
    # Normalize column names to match expected keys
    df.columns = [_normalize_key(c) for c in df.columns]
    return df.to_dict(orient="records")


@router.post("/category-bulk-upload", response_model=ApiResponse)
async def bulk_upload_categories(
    request: Request,
    file: UploadFile | None = File(default=None),
    filename: str | None = Query(
        default=None,
        description="Required when sending raw binary body (no multipart). Example: categories.xlsx",
    ),
    x_filename: str | None = Header(default=None, alias="X-Filename"),
    current_user=Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db),
):
    service = CategoryService(db)

    try:
        # 1) Read binary content either from multipart file or raw request body.
        if file is not None:
            contents = await file.read()
            effective_filename = file.filename
        else:
            contents = await request.body()
            effective_filename = filename or x_filename

        if not contents:
            return ApiResponse(success=False, message="No file content provided")

        # Basic size protection (reuse global upload size cap).
        if len(contents) > settings.MAX_FILE_SIZE:
            max_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
            return ApiResponse(
                success=False,
                message=f"File too large. Maximum size is {max_mb}MB",
            )

        ext = _detect_file_extension(effective_filename)

        # 2) Parse rows into list[dict] with normalized keys.
        records: list[dict]
        if ext == ".csv":
            records = _parse_csv_bytes(contents)
            records = [{_normalize_key(k): v for k, v in row.items()} for row in records]
        elif ext in {".xlsx", ".xls"}:
            records = _parse_excel_bytes(contents)
        else:
            # Try to infer: XLSX is a zip container starting with "PK".
            if contents[:2] == b"PK":
                records = _parse_excel_bytes(contents)
            else:
                # Fall back to CSV parsing.
                try:
                    records = _parse_csv_bytes(contents)
                    records = [{_normalize_key(k): v for k, v in row.items()} for row in records]
                except Exception as e:
                    raise ValueError(
                        "Unsupported file format. Provide .csv or .xlsx (or send filename via X-Filename/filename)."
                    ) from e

        if not records:
            return ApiResponse(success=False, message="No rows found in the uploaded file")

        # 3) Normalize/validate rows (collect row-level errors instead of failing the whole upload).
        temp_ids: set[int] = set()
        pending: list[dict] = []
        errors: list[dict] = []

        for idx, record in enumerate(records, start=2):
            try:
                row = {
                    _normalize_key(k): v
                    for k, v in (record or {}).items()
                    if k is not None
                }

                name = _parse_optional_str(row.get("name"))
                if not name:
                    errors.append({"row": idx, "error": "Missing required field: name"})
                    continue

                temp_id = _parse_optional_int(row.get("id"), field_name="id")
                parent_id = _parse_optional_int(
                    row.get("parent_id"), field_name="parent_id"
                )
                if temp_id is not None:
                    temp_ids.add(temp_id)

                pending.append(
                    {
                        "row_number": idx,
                        "temp_id": temp_id,
                        "parent_id": parent_id,
                        "name": name,
                        "slug": _parse_optional_str(row.get("slug")),
                        "description": _parse_optional_str(row.get("description")),
                        "image_url": _parse_optional_str(row.get("image_url")),
                        "is_active": _parse_optional_bool(
                            row.get("is_active"), field_name="is_active", default=True
                        ),
                        "sort_order": _parse_optional_int(
                            row.get("sort_order"), field_name="sort_order"
                        )
                        or 0,
                    }
                )
            except Exception as e:
                errors.append({"row": idx, "error": str(e)})

        created_id_map: dict[int, int] = {}
        inserted = 0
        skipped = 0
        skipped_rows: list[dict] = []

        # 4) Create categories, resolving parent references.
        progress = True
        while pending and progress:
            progress = False
            remaining: list[dict] = []

            for row in pending:
                try:
                    parent_id = row["parent_id"]

                    # Internal parent reference: parent_id refers to another row's "id" in this same file.
                    if parent_id is not None and parent_id in temp_ids:
                        if parent_id not in created_id_map:
                            remaining.append(row)
                            continue
                        parent_db_id = created_id_map[parent_id]
                    else:
                        parent_db_id = parent_id
                        if parent_db_id is not None:
                            parent = await service.repo.get_by_id(parent_db_id)
                            if not parent:
                                raise ValueError(f"Parent category {parent_db_id} not found")

                    slug = row["slug"]
                    if not slug:
                        base = slugify(row["name"])
                        if not base:
                            raise ValueError("Unable to generate slug from name")
                        slug = await _generate_unique_slug(service, base)

                    payload = CategoryCreate(
                        name=row["name"],
                        slug=slug,
                        description=row["description"],
                        image_url=row["image_url"],
                        is_active=row["is_active"],
                        sort_order=row["sort_order"],
                        parent_id=parent_db_id,
                    )

                    category = await service.create_category(payload)
                    inserted += 1
                    progress = True

                    if row["temp_id"] is not None:
                        created_id_map[row["temp_id"]] = category.id
                except Exception as e:
                    # For duplicate slug, treat as skipped (non-fatal).
                    message = str(e)
                    if "slug already exists" in message.lower():
                        skipped += 1
                        skipped_rows.append(
                            {
                                "row": row["row_number"],
                                "name": row.get("name"),
                                "slug": row.get("slug"),
                                "error": message,
                            }
                        )
                    else:
                        errors.append(
                            {
                                "row": row["row_number"],
                                "name": row.get("name"),
                                "slug": row.get("slug"),
                                "error": message,
                            }
                        )

            pending = remaining

        # 5) Anything still pending has unresolved internal parent references.
        for row in pending:
            errors.append(
                {
                    "row": row["row_number"],
                    "name": row.get("name"),
                    "slug": row.get("slug"),
                    "error": "Unresolved parent reference (parent row missing or failed)",
                }
            )

        return ApiResponse(
            success=True,
            message="Category bulk upload processed",
            data={
                "inserted": inserted,
                "skipped": skipped,
                "failed": len(errors),
                "skipped_rows": skipped_rows,
                "errors": errors,
            },
        )

    except Exception as e:
        return ApiResponse(success=False, message=f"Error during bulk upload: {str(e)}")
