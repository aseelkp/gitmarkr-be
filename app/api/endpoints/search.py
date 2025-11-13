from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.responses import ErrorDetail, StandardResponse
from app.services.bookmark import bookmark_service
from app.services.github import github_service


router = APIRouter()


@router.get("/users", response_model=StandardResponse)
async def search_users(
    query: str,
    page: int = 1,
    per_page: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        users = await github_service.search_users(query, page, per_page)
        return StandardResponse(
            success=True, message="Users searched successfully", data=users
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )


@router.get("/repositories", response_model=StandardResponse)
async def search_repositories(
    query: str,
    page: int = 1,
    per_page: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        repositories = await github_service.search_repositories(query, page, per_page)

        if "items" in repositories:
            repo_urls = [item["html_url"] for item in repositories["items"]]
            bookmarks_map = bookmark_service.get_bookmarks_by_urls(
                current_user.id, repo_urls, db
            )

            for item in repositories["items"]:
                repo_url = item.get("html_url")
                if repo_url in bookmarks_map:
                    item["is_bookmarked"] = True
                    item["bookmark_id"] = bookmarks_map[repo_url]
                else:
                    item["is_bookmarked"] = False
                    item["bookmark_id"] = None

        return StandardResponse(
            success=True,
            message="Repositories searched successfully",
            data=repositories,
        )
    except HTTPException as e:
        return StandardResponse(
            success=False,
            message=e.detail,
            errors=[ErrorDetail(code=str(e.status_code), message=e.detail)],
        )


@router.get("/users/{username}/repos", response_model=StandardResponse)
async def get_user_repositories(
    username: str,
    page: int = 1,
    per_page: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        repos = await github_service.get_user_repositories(username, page, per_page)

        if repos and isinstance(repos, list):
            repo_urls = [repo.get("html_url") for repo in repos if repo.get("html_url")]

            if repo_urls:
                bookmarks_map = bookmark_service.get_bookmarks_by_urls(
                    current_user.id, repo_urls, db
                )

                for repo in repos:
                    repo_url = repo.get("html_url")
                    if repo_url in bookmarks_map:
                        repo["is_bookmarked"] = True
                        repo["bookmark_id"] = bookmarks_map[repo_url]
                    else:
                        repo["is_bookmarked"] = False
                        repo["bookmark_id"] = None

        return StandardResponse(
            success=True, message="User repositories fetched successfully", data=repos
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
