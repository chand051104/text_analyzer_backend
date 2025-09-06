from pydantic import BaseModel
from typing import List, Optional


class WordFrequencyBase(BaseModel):
    """Base word frequency schema."""
    word: str
    frequency: int


class WordFrequency(WordFrequencyBase):
    """Schema for word frequency response."""
    id: int
    user_id: int
    
    class Config:
        from_attributes = True


class ParagraphWordFrequency(BaseModel):
    """Schema for paragraph-specific word frequency."""
    paragraph_id: int
    frequency: int
    
    class Config:
        from_attributes = True


class WordSearchResult(BaseModel):
    """Schema for word search results."""
    paragraph_id: int
    submission_id: int
    submission_title: Optional[str]
    paragraph_content: str
    word_frequency: int
    total_word_count: int
    created_at: str
    relevance_score: float


class WordSearchResponse(BaseModel):
    """Schema for word search response."""
    word: str
    total_frequency: int
    results: List[WordSearchResult]
    total_results: int


class UserWordStats(BaseModel):
    """Schema for user word statistics."""
    total_unique_words: int
    total_word_count: int
    top_words: List[WordFrequency]
