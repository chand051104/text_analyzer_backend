from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.word_frequency import WordFrequency
from app.schemas.word_frequency import WordSearchResponse, WordSearchResult, UserWordStats
from app.services.text_processor import TextProcessor

router = APIRouter(prefix="/analysis", tags=["word analysis"])


@router.get("/search/{word}", response_model=WordSearchResponse)
async def search_word(
    word: str,
    limit: int = Query(10, ge=1, le=50, description="Number of results to return"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Search for a word and return top paragraphs where it occurs most frequently."""
    
    # Clean and validate search word
    clean_word = word.lower().strip()
    if not clean_word:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search word cannot be empty"
        )
    
    # Get total frequency using existing service method
    total_frequency_result = db.query(
        func.sum(WordFrequency.frequency).label('total_frequency')
    ).filter(
        WordFrequency.user_id == current_user.id,
        WordFrequency.word == clean_word
    ).first()
    
    total_frequency = total_frequency_result.total_frequency or 0
    
    
    results = TextProcessor.get_top_paragraphs_for_word(
        db, current_user.id, clean_word, limit
    )
    
    # Convert to response format
    search_results = []
    for result in results:
        # Calculate relevance score (frequency / total words in paragraph)
        relevance_score = result.frequency / result.word_count if result.word_count > 0 else 0
        
        search_results.append(WordSearchResult(
            paragraph_id=result.id,
            submission_id=result.submission_id,
            submission_title=getattr(result, 'submission_title', None),
            paragraph_content=result.content,
            word_frequency=result.frequency,
            total_word_count=result.word_count,
            created_at=result.created_at.isoformat(),
            relevance_score=round(relevance_score, 4)
        ))
    
    return WordSearchResponse(
        word=clean_word,
        total_frequency=total_frequency,
        results=search_results,
        total_results=len(search_results)
    )


@router.get("/stats/words", response_model=UserWordStats)
async def get_word_statistics(
    top_n: int = Query(20, ge=1, le=100, description="Number of top words to return"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get word statistics for the current user."""
    
    
    stats = TextProcessor.get_user_word_statistics(db, current_user.id, top_n)
    return stats


@router.get("/words/", response_model=List[dict])
async def get_user_words(
    search: str = Query(None, description="Search for words containing this substring"),
    min_frequency: int = Query(1, ge=1, description="Minimum word frequency"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's words with optional filtering and pagination."""
    
    
    result = TextProcessor.get_user_words_paginated(
        db, current_user.id, search, min_frequency, page, size
    )
    return result
