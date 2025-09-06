from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from typing import List

from app.models.submission import Submission, Paragraph
from app.models.word_frequency import WordFrequency, ParagraphWordFrequency
from app.schemas.submission import SubmissionCreate, SubmissionUpdate
from app.services.text_processor import TextProcessor


class SubmissionService:
    """Service for submission-related operations."""
    
    @staticmethod
    def create_submission(db: Session, user_id: int, submission_create: SubmissionCreate) -> Submission:
        """Create a new submission with paragraphs."""
        
        if not submission_create.paragraphs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one paragraph is required"
            )
        
        # Create submission
        db_submission = Submission(
            user_id=user_id,
            title=submission_create.title,
            content="\n\n".join(submission_create.paragraphs),  # Combined content
            word_count=0  # Will be updated after processing paragraphs
        )
        
        db.add(db_submission)
        db.flush()  # Get the ID
        
        # Process each paragraph
        total_word_count = 0
        for idx, paragraph_content in enumerate(submission_create.paragraphs):
            # Process paragraph text
            words, word_frequencies, word_count = TextProcessor.process_paragraph(paragraph_content)
            total_word_count += word_count
            
            # Create paragraph record
            db_paragraph = Paragraph(
                submission_id=db_submission.id,
                content=paragraph_content,
                word_count=word_count,
                order_index=idx
            )
            
            db.add(db_paragraph)
            db.flush()  # Get the ID
            
            # Update word frequencies (this will be done by Celery task in production)
            TextProcessor.update_user_word_frequencies(
                db, user_id, db_paragraph.id, word_frequencies
            )
        
        # Update submission word count
        db_submission.word_count = total_word_count
        
        db.commit()
        db.refresh(db_submission)
        
        return db_submission
    
    @staticmethod
    def get_user_submissions(
        db: Session, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[Submission], int]:
        """Get user's submissions with pagination."""
        
        # Get total count
        total = db.query(Submission).filter(Submission.user_id == user_id).count()
        
        # Get submissions with pagination
        submissions = db.query(Submission).filter(
            Submission.user_id == user_id
        ).order_by(
            Submission.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        return submissions, total
    
    @staticmethod
    def get_submission_by_id(db: Session, submission_id: int, user_id: int) -> Submission:
        """Get a specific submission by ID (user must own it)."""
        
        submission = db.query(Submission).filter(
            Submission.id == submission_id,
            Submission.user_id == user_id
        ).first()
        
        if not submission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Submission not found"
            )
        
        return submission
    
    @staticmethod
    def update_submission(
        db: Session, 
        submission_id: int, 
        user_id: int, 
        submission_update: SubmissionUpdate
    ) -> Submission:
        """Update submission metadata (not content)."""
        
        submission = db.query(Submission).filter(
            Submission.id == submission_id,
            Submission.user_id == user_id
        ).first()
        
        if not submission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Submission not found"
            )
        
        # Update fields
        update_data = submission_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(submission, field, value)
        
        db.commit()
        db.refresh(submission)
        
        return submission
    
    @staticmethod
    def delete_submission(db: Session, submission_id: int, user_id: int) -> bool:
        """Delete a submission and all related data."""
        
        submission = db.query(Submission).filter(
            Submission.id == submission_id,
            Submission.user_id == user_id
        ).first()
        
        if not submission:
            return False
        
        # Delete submission (cascades to paragraphs and word frequencies)
        db.delete(submission)
        db.commit()
        
        return True
