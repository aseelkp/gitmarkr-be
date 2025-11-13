import csv
import io
from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.bookmark import (
    BookmarkCreate,
    BookmarkDeleteRequest,
    BookmarkDeleteResponse,
    BookmarkImportResponse,
    BookmarkResponse,
)
from app.schemas.responses import ErrorDetail, PaginationInfo, StandardResponse
from app.services.bookmark import bookmark_service


router = APIRouter()


@router.post("/", response_model=StandardResponse)
async def create_bookmark(
    bookmark_data: BookmarkCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        bookmark = await bookmark_service.create_bookmark(
            bookmark_data, current_user.id, db
        )
        return StandardResponse(
            success=True,
            message="Bookmark created successfully",
            data=BookmarkResponse.model_validate(bookmark),
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            message="An error occurred",
            errors=[ErrorDetail(code="internal_server_error", message=str(e))],
        )


@router.get("/", response_model=StandardResponse)
async def get_bookmarks(
    page: int = 1,
    per_page: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    try:
        bookmarks, total = bookmark_service.get_bookmarks(
            current_user.id, db, page, per_page
        )
        return StandardResponse(
            success=True,
            message="Bookmarks fetched successfully",
            data=[BookmarkResponse.model_validate(bookmark) for bookmark in bookmarks],
            pagination=PaginationInfo(
                total=total, page=page, per_page=per_page, total_pages=total // per_page + 1
            ),
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )


@router.delete("/{bookmark_id}", response_model=StandardResponse)
async def delete_bookmark(
    bookmark_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        success = bookmark_service.delete_bookmark(bookmark_id, current_user.id, db)
        return StandardResponse(
            success=True, message="Bookmark deleted successfully", data=success
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            message="An error occurred",
            errors=[ErrorDetail(code="internal_server_error", message=str(e))],
        )


@router.delete("/bulk", response_model=StandardResponse)
async def delete_bookmarks(
    delete_request: BookmarkDeleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    try:
        success_count, failed_count, errors = bookmark_service.delete_bookmarks(
            delete_request.ids, current_user.id, db
        )
        return StandardResponse(
            success=True,
            message="Bookmarks deleted successfully",
            data=BookmarkDeleteResponse(
                success_count=success_count,
                failed_count=failed_count,
                errors=errors,
            ),
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            message="An error occurred",
            errors=[ErrorDetail(code="internal_server_error", message=str(e))],
        )


@router.post("/import-from-csv", response_model=StandardResponse)
async def import_bookmarks_from_csv(
    csv_file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if not csv_file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=400, detail="Invalid file type. Please upload a CSV file."
        )

    try:
        contents = await csv_file.read()
        csv_rows = io.StringIO(contents.decode("utf-8"))
        reader = csv.DictReader(csv_rows)
        rows = [row for row in reader]

        if not rows:
            raise HTTPException(
                status_code=400, detail="No data found in the CSV file."
            )

        (
            success_count,
            failed_count,
            errors,
            imported_bookmarks,
        ) = await bookmark_service.import_bookmarks_from_csv(current_user.id, rows, db)
        return StandardResponse(
            success=True,
            message="Bookmarks imported successfully",
            data=BookmarkImportResponse(
                success_count=success_count,
                failed_count=failed_count,
                errors=errors,
                imported_bookmarks=[
                    BookmarkResponse.model_validate(bookmark)
                    for bookmark in imported_bookmarks
                ],
            ),
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            message="An error occurred",
            errors=[ErrorDetail(code="internal_server_error", message=str(e))],
        )


@router.get("/analytics", response_model=StandardResponse)
async def get_bookmark_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        analytics = bookmark_service.get_bookmark_analytics(current_user.id, db)
        return StandardResponse(
            success=True,
            message="Bookmark analytics fetched successfully",
            data=analytics,
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )
