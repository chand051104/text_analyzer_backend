import re
from collections import Counter
from typing import Dict, List
from sqlalchemy.orm import Session

from app.models.word_frequency import WordFrequency, ParagraphWordFrequency
from app.models.submission import Paragraph


class TextProcessor:
    """Service for processing text and computing word frequencies."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text for processing."""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces and hyphens
        text = re.sub(r'[^a-z0-9\s\-]', '', text)
        
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    @staticmethod
    def extract_words(text: str) -> List[str]:
        """Extract words from cleaned text."""
        cleaned_text = TextProcessor.clean_text(text)
        
        # Split on whitespace and filter out empty strings
        words = [word for word in cleaned_text.split() if word and len(word) > 1]
        
        # Remove common stop words (basic set)
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us',
            'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'
        }
        
        # Filter out stop words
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
            # Get or create user word frequency record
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
                db.flush()  # Get the ID
            else:
                user_word_freq.frequency += frequency
            
            # Create paragraph word frequency record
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
        
        # Query to get paragraphs with word frequencies, ordered by frequency
        results = db.query(
            Paragraph.id,
            Paragraph.submission_id,
            Paragraph.content,
            Paragraph.word_count,
            Paragraph.created_at,
            ParagraphWordFrequency.frequency,
            WordFrequency.word
        ).join(
            ParagraphWordFrequency, Paragraph.id == ParagraphWordFrequency.paragraph_id
        ).join(
            WordFrequency, ParagraphWordFrequency.word_frequency_id == WordFrequency.id
        ).filter(
            WordFrequency.user_id == user_id,
            WordFrequency.word == word.lower()
        ).order_by(
            ParagraphWordFrequency.frequency.desc(),
            Paragraph.created_at.desc()
        ).limit(limit).all()
        
        return results
