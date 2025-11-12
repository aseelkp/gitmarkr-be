import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id" , ondelete="CASCADE"), nullable=False)
    repo_name = Column(String, nullable=False)
    repo_url = Column(String, nullable=False)
    repo_description = Column(String, nullable=False)
    repo_stars = Column(Integer, nullable=False)
    repo_forks = Column(Integer, nullable=False)
    repo_language = Column(String, nullable=False)
    ownre_username = Column(String, nullable=False)
    bookmarked_at = Column(DateTime, default=func.now())
    

    user = relationship("User", back_populates="bookmarks")