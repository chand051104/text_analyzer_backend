from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.session import Base


class User(Base):
    """User model for authentication and user management."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships with proper cascade
    submissions = relationship(
        "Submission", 
        back_populates="user", 
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    word_frequencies = relationship(
        "WordFrequency", 
        back_populates="user", 
        cascade="all, delete-orphan",
        passive_deletes=True
    )
