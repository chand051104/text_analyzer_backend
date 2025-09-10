from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models.submission import Submission, Paragraph
from app.models.word_frequency import WordFrequency, ParagraphWordFrequency
from app.schemas.submission import SubmissionCreate, SubmissionUpdate
from app.services.text_processor import TextProcessor


class SubmissionService:
    """Service for submission-related operations."""
    
    @staticmethod
    def create_submission(db: Session, user_id: int, submission_create: SubmissionCreate) -> Submission:
        """Create a new submission with paragraphs and process word frequencies."""
        
        try:
            # Create submission record
            db_submission = Submission(
                user_id=user_id,
                title=submission_create.title,
                content="\n\n".join(submission_create.paragraphs),
                word_count=0  # Will be updated after processing
            )
            
            db.add(db_submission)
            db.flush()  # Get the submission ID
            
            total_word_count = 0
            
            # Create paragraph records and process word frequencies
            for i, paragraph_content in enumerate(submission_create.paragraphs):
                # Process paragraph text
                words, word_frequencies, word_count = TextProcessor.process_paragraph(paragraph_content)
                total_word_count += word_count
                
                # Create paragraph record
                paragraph = Paragraph(
                    submission_id=db_submission.id,
                    content=paragraph_content,
                    order_index=i,
                    word_count=word_count
                )
                db.add(paragraph)
                db.flush()  # Get paragraph ID
                
                # Update word frequencies synchronously for immediate availability
                TextProcessor.update_user_word_frequencies(
                    db, user_id, paragraph.id, word_frequencies
                )
            
            # Update submission word count
            db_submission.word_count = total_word_count
            
            db.commit()
            db.refresh(db_submission)
            
            return db_submission
            
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error creating submission: {str(e)}"
            )
    
    @staticmethod
    def get_user_submissions(
        db: Session, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 10
    ) -> Tuple[List[Submission], int]:
        """Get paginated submissions for a user."""
        
        query = db.query(Submission).filter(Submission.user_id == user_id)
        total = query.count()
        
        submissions = query.order_by(
            Submission.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        return submissions, total
    
    @staticmethod
    def get_submission_by_id(db: Session, submission_id: int, user_id: int) -> Submission:
        """Get a specific submission by ID for a user."""
        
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
        
        submission = SubmissionService.get_submission_by_id(db, submission_id, user_id)
        
        # Update only metadata fields
        update_data = submission_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            if field in ["title"]:  # Only allow title updates
                setattr(submission, field, value)
        
        try:
            db.commit()
            db.refresh(submission)
            return submission
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error updating submission: {str(e)}"
            )
    
    @staticmethod
    def delete_submission(db: Session, submission_id: int, user_id: int) -> bool:
        """Delete a submission and all related data with proper cascade."""
        
        try:
            # Get submission with ownership check
            submission = SubmissionService.get_submission_by_id(db, submission_id, user_id)
            
            # SQLAlchemy will handle cascade deletes due to our relationship configurations
            # This will delete:
            # 1. The submission
            # 2. All associated paragraphs (via cascade)
            # 3. All paragraph_word_frequencies (via cascade)
            # 4. Update global word_frequencies (we need to handle this manually)
            
            # First, get all paragraph IDs for this submission
            paragraph_ids = [p.id for p in submission.paragraphs]
            
            if paragraph_ids:
                # Get all word frequencies that will be affected
                affected_word_freqs = db.query(ParagraphWordFrequency).filter(
                    ParagraphWordFrequency.paragraph_id.in_(paragraph_ids)
                ).all()
                
                # Update global word frequencies before deletion
                for pwf in affected_word_freqs:
                    global_wf = db.query(WordFrequency).filter(
                        WordFrequency.id == pwf.word_frequency_id
                    ).first()
                    if global_wf:
                        global_wf.frequency -= pwf.frequency
                        if global_wf.frequency <= 0:
                            db.delete(global_wf)
            
            # Delete the submission (cascade will handle the rest)
            db.delete(submission)
            db.commit()
            
            return True
            
        except HTTPException:
            # Re-raise HTTP exceptions (like 404)
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error deleting submission: {str(e)}"
            )
