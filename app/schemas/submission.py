from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ParagraphBase(BaseModel):
    """Base paragraph schema."""
    content: str


class ParagraphCreate(ParagraphBase):
    """Schema for paragraph creation."""
    pass


class Paragraph(ParagraphBase):
    """Schema for paragraph response."""
    id: int
    submission_id: int
    word_count: int
    order_index: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubmissionBase(BaseModel):
    """Base submission schema."""
    title: Optional[str] = None


class SubmissionCreate(SubmissionBase):
    """Schema for submission creation."""
    paragraphs: List[str]  # List of paragraph content strings


class SubmissionUpdate(BaseModel):
    """Schema for submission updates."""
    title: Optional[str] = None


class Submission(SubmissionBase):
    """Schema for submission response."""
    id: int
    user_id: int
    word_count: int
    created_at: datetime
    paragraphs: List[Paragraph] = []
    
    class Config:
        from_attributes = True


class SubmissionList(BaseModel):
    """Schema for paginated submission list."""
    items: List[Submission]
    total: int
    page: int
    size: int
    pages: int
