
from datetime import datetime
import re
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator

class BookmarkBase(BaseModel):
    repo_name: str = Field(..., min_length=3, max_length=100)
    repo_url: str = Field(..., format="uri")
    repo_description: str = Field(..., nullable=True, max_length=500)
    repo_stars: int = Field(..., ge=0)
    repo_forks: int = Field(..., ge=0)
    repo_language: str = Field(..., nullable=True, max_length=50)
    owner_username: str = Field(..., min_length=3, max_length=50)

    @field_validator("repo_url")
    @classmethod
    def validate_repo_url(cls, v : str) -> str:
        if not v.startswith("https://github.com/"):
            raise ValueError("Repository URL must start with https://github.com/")

        parts = v.replace("https://github.com/", "").split("/")
        if len(parts) < 2:
            raise ValueError("Repository URL must be in the format https://github.com/owner/repository")

        return v

    @field_validator("owner_username")
    @classmethod
    def validate_owner_username(cls, v : str) -> str:
        if not re.match(r"^[a-zA-Z0-9]([a-zA-Z0-9]|-(?![.-])){0,38}$", v):
            raise ValueError("Invalid GitHub username format")
        return v

class BookmarkCreate(BookmarkBase):
    pass

class BookmarkResponse(BookmarkBase):
    id : UUID = Field(..., description="The unique identifier for the bookmark")
    user_id : UUID = Field(..., description="The unique identifier for the user")
    bookmarked_at : datetime = Field(..., description="The date and time the bookmark was created")

    model_config = ConfigDict(from_attributes=True)

class BookmarkCSVRow(BaseModel):
    repo_url: Optional[str] = Field(None, description="The URL of the repository")
    owner_repo : Optional[str] = Field(None, description="The owner and repository name , Example: owner/repository" )

    @field_validator("owner_repo")
    @classmethod
    def validate_owner_repo(cls, v : Optional[str]) -> Optional[str]:
        if v is not None:
            parts = v.split("/")
            if len(parts) < 2:
                raise ValueError("Owner and repository name must be in the format owner/repository")

            if not all(re.match(r"^[a-zA-Z0-9]([a-zA-Z0-9]|-(?![.-])){0,38}$", part) for part in parts):
                raise ValueError("Invalid owner or repository name format")

            return v

    def get_repo_url(self) -> Optional[str]:
        if self.repo_url:
            return self.repo_url
        if self.owner_repo:
            return f"https://github.com/{self.owner_repo}"
        raise ValueError("Either repo_url or owner_repo must be provided")

class BookmarkUpdate(BookmarkBase):
    pass
class BookmarkImportResponse(BaseModel):
    success_count: int = Field(..., description="The number of successfully imported bookmarks")
    failed_count: int = Field(..., description="The number of failed imports")
    errors: Optional[list[str]] = Field(None, description="The errors that occurred during import")
    imported_bookmarks: Optional[list[BookmarkResponse]] = Field(None, description="The imported bookmarks")

    model_config = ConfigDict(from_attributes=True)

class BookmarkDeleteResponse(BaseModel):
    success_count: int = Field(..., description="The number of successfully deleted bookmarks")
    failed_count: int = Field(..., description="The number of failed deletions")
    errors: Optional[list[str]] = Field(None, description="The errors that occurred during deletion")

    model_config = ConfigDict(from_attributes=True)

class BookmarkDeleteRequest(BaseModel):
    ids: list[UUID] = Field(..., description="The IDs of the bookmarks to delete")

    @field_validator("ids")
    @classmethod
    def validate_ids(cls, v : list[UUID]) -> list[UUID]:
        if len(v) == 0:
            raise ValueError("At least one bookmark ID must be provided")
        return v