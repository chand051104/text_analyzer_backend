from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Submission(Base):
    """Model for storing user paragraph submissions."""
    
    __tablename__ = "submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=True)
    content = Column(Text, nullable=False)
    word_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships with proper cascade
    user = relationship("User", back_populates="submissions")
    paragraphs = relationship(
        "Paragraph", 
        back_populates="submission", 
        cascade="all, delete-orphan",
        passive_deletes=True
    )


class Paragraph(Base):
    """Model for individual paragraphs within a submission."""
    
    __tablename__ = "paragraphs"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(
        Integer, 
        ForeignKey("submissions.id", ondelete="CASCADE"), 
        nullable=False
    )
    content = Column(Text, nullable=False)
    word_count = Column(Integer, nullable=False, default=0)
    order_index = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships with proper cascade
    submission = relationship("Submission", back_populates="paragraphs")
    paragraph_word_frequencies = relationship(
        "ParagraphWordFrequency",
        back_populates="paragraph",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
