from typing import List
from uuid import UUID
from fastapi import HTTPException, UploadFile
from sqlalchemy import and_
from sqlalchemy.orm import Session
from app.models import bookmark
from app.models.bookmark import Bookmark
from app.schemas.bookmark import BookmarkCSVRow, BookmarkCreate
from app.services.github import github_service


class BookmarkService:
    def __init__(self) -> None:
        pass

    async def create_bookmark(
        self, bookmark: BookmarkCreate, user_id: UUID, db: Session
    ) -> Bookmark:

        existing = (
            db.query(Bookmark)
            .filter(
                and_(
                    Bookmark.user_id == user_id, Bookmark.repo_url == bookmark.repo_url
                )
            )
            .first()
        )

        if existing:
            raise HTTPException(status_code=400, detail="Bookmark already exists")

        new_bookmark = Bookmark(user_id=user_id, **bookmark.model_dump())

        db.add(new_bookmark)
        db.commit()
        db.refresh(new_bookmark)

        return new_bookmark

    def get_bookmarks(
        self, user_id: UUID, db: Session, page: int = 1, per_page: int = 10
    ):

        query = (
            db.query(Bookmark)
            .filter(Bookmark.user_id == user_id)
            .order_by(Bookmark.bookmarked_at.desc())
        )
        total = query.count()

        bookmarks = query.offset((page - 1) * per_page).limit(per_page).all()

        return bookmarks, total

    def delete_bookmark(self, bookmark_id: UUID, user_id: UUID, db: Session) -> bool:

        bookmark = (
            db.query(Bookmark)
            .filter(and_(Bookmark.id == bookmark_id, Bookmark.user_id == user_id))
            .first()
        )

        if not bookmark:
            raise HTTPException(status_code=404, detail="Bookmark not found")

        db.delete(bookmark)
        db.commit()

        return True

    def delete_bookmarks(self, ids: list[UUID], user_id: UUID, db: Session):

        bookmarks = (
            db.query(Bookmark)
            .filter(and_(Bookmark.id.in_(ids), Bookmark.user_id == user_id))
            .all()
        )

        if not bookmarks:
            raise HTTPException(status_code=404, detail="Bookmarks not found")

        success_count = len(bookmarks)
        failed_count = len(ids) - success_count

        errors = []
        if failed_count > 0:
            found_ids = [bookmark.id for bookmark in bookmarks]
            missing_ids = [id for id in ids if id not in found_ids]
            errors = [f"Bookmark with ID {id} not found" for id in missing_ids]

        for bookmark in bookmarks:
            db.delete(bookmark)

        db.commit()

        return success_count, failed_count, errors

    async def import_bookmarks_from_csv(
        self, user_id: UUID, csv_rows: List[BookmarkCSVRow], db: Session
    ):

        success_count = 0
        failed_count = 0
        errors = []
        imported_bookmarks = []

        for csv_row in csv_rows:
            try:
                repo_url = csv_row.get("repo_url") or csv_row.get("owner_repo")

                if not repo_url:
                    errors.append(f"Repo URL is required for row {csv_row}")
                    continue

                if not repo_url.startswith("https://github.com/"):
                    errors.append(f"Invalid repository URL: {repo_url}")
                    continue

                github_data = await github_service.validate_repository_exists(repo_url)
                bookmark_data = github_service.formate_repository_details(github_data)

                bookmark_data = BookmarkCreate(**bookmark_data)

                existing = (
                    db.query(Bookmark)
                    .filter(
                        and_(
                            Bookmark.user_id == user_id,
                            Bookmark.repo_url == bookmark_data.repo_url,
                        )
                    )
                    .first()
                )

                if existing:
                    errors.append(f"Bookmark already exists: {repo_url}")
                    continue

                bookmark = await self.create_bookmark(bookmark_data, user_id, db)

                imported_bookmarks.append(bookmark)
                success_count += 1
            except Exception as e:
                errors.append(f"Error importing bookmark: {str(e)}")
                failed_count += 1

        return success_count, failed_count, errors, imported_bookmarks


bookmark_service = BookmarkService()    