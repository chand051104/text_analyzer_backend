import re
from collections import Counter
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models.word_frequency import WordFrequency, ParagraphWordFrequency
from app.models.submission import Paragraph, Submission
from app.schemas.word_frequency import UserWordStats


class TextProcessor:
    """Service for processing text and computing word frequencies."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text for processing."""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s\-]', '', text)
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        return text
    
    @staticmethod
    def extract_words(text: str) -> List[str]:
        """Extract words from cleaned text."""
        cleaned_text = TextProcessor.clean_text(text)
        words = [word for word in cleaned_text.split() if word and len(word) > 1]
        
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us',
            'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'
        }
        
        words = [word for word in words if word not in stop_words]
        return words
    
    @staticmethod
    def count_words(words: List[str]) -> Dict[str, int]:
        """Count word frequencies."""
        return dict(Counter(words))
    
    @staticmethod
    def process_paragraph(paragraph_content: str) -> tuple[List[str], Dict[str, int], int]:
        """Process a single paragraph and return words, frequencies, and word count."""
        words = TextProcessor.extract_words(paragraph_content)
        word_frequencies = TextProcessor.count_words(words)
        word_count = len(words)
        return words, word_frequencies, word_count
    
    @staticmethod
    def update_user_word_frequencies(
        db: Session,
        user_id: int,
        paragraph_id: int,
        word_frequencies: Dict[str, int]
    ) -> None:
        """Update user's global word frequencies and paragraph-specific frequencies."""
        
        for word, frequency in word_frequencies.items():
            user_word_freq = db.query(WordFrequency).filter(
                WordFrequency.user_id == user_id,
                WordFrequency.word == word
            ).first()
            
            if not user_word_freq:
                user_word_freq = WordFrequency(
                    user_id=user_id,
                    word=word,
                    frequency=frequency
                )
                db.add(user_word_freq)
                db.flush()
            else:
                user_word_freq.frequency += frequency
            
            paragraph_word_freq = ParagraphWordFrequency(
                word_frequency_id=user_word_freq.id,
                paragraph_id=paragraph_id,
                frequency=frequency
            )
            db.add(paragraph_word_freq)
        
        db.commit()
    
    @staticmethod
    def get_top_paragraphs_for_word(
        db: Session,
        user_id: int,
        word: str,
        limit: int = 10
    ) -> List[tuple]:
        """Get top paragraphs where a word occurs most frequently for a user."""
        
        results = db.query(
            Paragraph.id,
            Paragraph.submission_id,
            Paragraph.content,
            Paragraph.word_count,
            Paragraph.created_at,
            ParagraphWordFrequency.frequency,
            WordFrequency.word,
            Submission.title.label('submission_title')  # Added this
        ).join(
            ParagraphWordFrequency, Paragraph.id == ParagraphWordFrequency.paragraph_id
        ).join(
            WordFrequency, ParagraphWordFrequency.word_frequency_id == WordFrequency.id
        ).join(
            Submission, Paragraph.submission_id == Submission.id  # Added this join
        ).filter(
            WordFrequency.user_id == user_id,
            WordFrequency.word == word.lower()
        ).order_by(
            ParagraphWordFrequency.frequency.desc(),
            Paragraph.created_at.desc()
        ).limit(limit).all()
        
        return results
    
    @staticmethod
    def get_user_word_statistics(db: Session, user_id: int, top_n: int = 20) -> UserWordStats:
        """Get word statistics for a user."""
        
        # Get total unique words count
        unique_words_count = db.query(WordFrequency).filter(
            WordFrequency.user_id == user_id
        ).count()
        
        # Get total word count across all submissions
        total_word_count_result = db.query(
            func.sum(WordFrequency.frequency).label('total_count')
        ).filter(
            WordFrequency.user_id == user_id
        ).first()
        
        total_word_count = total_word_count_result.total_count or 0
        
        # Get top words
        top_words = db.query(WordFrequency).filter(
            WordFrequency.user_id == user_id
        ).order_by(
            desc(WordFrequency.frequency)
        ).limit(top_n).all()
        
        return UserWordStats(
            total_unique_words=unique_words_count,
            total_word_count=total_word_count,
            top_words=top_words
        )
    
    @staticmethod
    def get_user_words_paginated(
        db: Session,
        user_id: int,
        search: Optional[str] = None,
        min_frequency: int = 1,
        page: int = 1,
        size: int = 20
    ) -> dict:
        """Get user's words with filtering and pagination."""
        
        query = db.query(WordFrequency).filter(
            WordFrequency.user_id == user_id,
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
