from sqlalchemy import Column, Integer, String, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.db.session import Base


class WordFrequency(Base):
    """Model for storing word frequency data per user."""
    
    __tablename__ = "word_frequencies"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    word = Column(String(100), nullable=False, index=True)
    frequency = Column(Integer, nullable=False, default=0)
    
    # Relationships with proper cascade
    user = relationship("User", back_populates="word_frequencies")
    paragraph_frequencies = relationship(
        "ParagraphWordFrequency", 
        back_populates="word_frequency", 
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    
    # Composite index for efficient user+word lookups
    __table_args__ = (
        Index('idx_user_word', 'user_id', 'word'),
    )


class ParagraphWordFrequency(Base):
    """Model for tracking word frequency within specific paragraphs."""
    
    __tablename__ = "paragraph_word_frequencies"
    
    id = Column(Integer, primary_key=True, index=True)
    word_frequency_id = Column(
        Integer, 
        ForeignKey("word_frequencies.id", ondelete="CASCADE"), 
        nullable=False
    )
    paragraph_id = Column(
        Integer, 
        ForeignKey("paragraphs.id", ondelete="CASCADE"), 
        nullable=False
    )
    frequency = Column(Integer, nullable=False, default=0)
    
    # Relationships
    word_frequency = relationship("WordFrequency", back_populates="paragraph_frequencies")
    paragraph = relationship("Paragraph", back_populates="paragraph_word_frequencies")
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('idx_word_paragraph', 'word_frequency_id', 'paragraph_id'),
    )
