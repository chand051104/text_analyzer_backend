from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.submission import Submission, Paragraph
from app.models.word_frequency import WordFrequency, ParagraphWordFrequency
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
    
    # Clean and normalize the search word
    clean_word = word.lower().strip()
    
    if not clean_word:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search word cannot be empty"
        )
    
    # Get total frequency of the word for the user
    total_frequency_result = db.query(
        func.sum(WordFrequency.frequency).label('total_frequency')
    ).filter(
        WordFrequency.user_id == current_user.id,
        WordFrequency.word == clean_word
    ).first()
    
    total_frequency = total_frequency_result.total_frequency or 0
    
    # Get top paragraphs with the word
    results = db.query(
        Paragraph.id.label('paragraph_id'),
        Paragraph.submission_id,
        Paragraph.content.label('paragraph_content'),
        Paragraph.word_count.label('total_word_count'),
        Paragraph.created_at,
        Submission.title.label('submission_title'),
        ParagraphWordFrequency.frequency.label('word_frequency')
    ).join(
        ParagraphWordFrequency, Paragraph.id == ParagraphWordFrequency.paragraph_id
    ).join(
        WordFrequency, ParagraphWordFrequency.word_frequency_id == WordFrequency.id
    ).join(
        Submission, Paragraph.submission_id == Submission.id
    ).filter(
        WordFrequency.user_id == current_user.id,
        WordFrequency.word == clean_word
    ).order_by(
        desc(ParagraphWordFrequency.frequency),
        desc(Paragraph.created_at)
    ).limit(limit).all()
    
    # Convert to response format
    search_results = []
    for result in results:
        # Calculate relevance score (frequency / total words in paragraph)
        relevance_score = result.word_frequency / result.total_word_count if result.total_word_count > 0 else 0
        
        search_results.append(WordSearchResult(
            paragraph_id=result.paragraph_id,
            submission_id=result.submission_id,
            submission_title=result.submission_title,
            paragraph_content=result.paragraph_content,
            word_frequency=result.word_frequency,
            total_word_count=result.total_word_count,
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
    
    # Get total unique words count
    unique_words_count = db.query(WordFrequency).filter(
        WordFrequency.user_id == current_user.id
    ).count()
    
    # Get total word count across all submissions
    total_word_count_result = db.query(
        func.sum(WordFrequency.frequency).label('total_count')
    ).filter(
        WordFrequency.user_id == current_user.id
    ).first()
    
    total_word_count = total_word_count_result.total_count or 0
    
    # Get top words
    top_words = db.query(WordFrequency).filter(
        WordFrequency.user_id == current_user.id
    ).order_by(
        desc(WordFrequency.frequency)
    ).limit(top_n).all()
    
    return UserWordStats(
        total_unique_words=unique_words_count,
        total_word_count=total_word_count,
        top_words=top_words
    )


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
    
    query = db.query(WordFrequency).filter(
        WordFrequency.user_id == current_user.id,
        WordFrequency.frequency >= min_frequency
    )
    
    # Apply search filter if provided
    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(WordFrequency.word.like(search_term))
    
    # Apply pagination
    skip = (page - 1) * size
    words = query.order_by(
        desc(WordFrequency.frequency),
        WordFrequency.word
    ).offset(skip).limit(size).all()
    
    # Get total count for pagination info
    total = query.count()
    
    return {
        "words": [{"word": w.word, "frequency": w.frequency} for w in words],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size
    }
