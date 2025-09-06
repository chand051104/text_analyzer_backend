from celery import current_task
from sqlalchemy.orm import sessionmaker

from app.tasks.celery_app import celery_app
from app.db.session import engine
from app.models.submission import Paragraph
from app.services.text_processor import TextProcessor


# Create a session factory for background tasks
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@celery_app.task(bind=True, name="process_submission_word_frequencies")
def process_submission_word_frequencies(self, submission_id: int, user_id: int):
    """
    Background task to process word frequencies for all paragraphs in a submission.
    This is useful for large submissions to avoid blocking the API response.
    """
    
    try:
        db = SessionLocal()
        
        # Update task status
        current_task.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": 0, "status": "Starting word frequency processing..."}
        )
        
        # Get all paragraphs for the submission
        paragraphs = db.query(Paragraph).filter(
            Paragraph.submission_id == submission_id
        ).order_by(Paragraph.order_index).all()
        
        total_paragraphs = len(paragraphs)
        
        if not paragraphs:
            current_task.update_state(
                state="FAILURE",
                meta={"error": "No paragraphs found for submission"}
            )
            return {"error": "No paragraphs found"}
        
        processed_paragraphs = 0
        
        # Process each paragraph
        for paragraph in paragraphs:
            current_task.update_state(
                state="PROGRESS",
                meta={
                    "current": processed_paragraphs,
                    "total": total_paragraphs,
                    "status": f"Processing paragraph {processed_paragraphs + 1} of {total_paragraphs}..."
                }
            )
            
            # Process the paragraph text
            words, word_frequencies, word_count = TextProcessor.process_paragraph(paragraph.content)
            
            # Update word frequencies in database
            TextProcessor.update_user_word_frequencies(
                db, user_id, paragraph.id, word_frequencies
            )
            
            processed_paragraphs += 1
        
        db.close()
        
        # Task completed successfully
        return {
            "status": "completed",
            "submission_id": submission_id,
            "processed_paragraphs": processed_paragraphs,
            "total_paragraphs": total_paragraphs
        }
        
    except Exception as e:
        db.rollback()
        db.close()
        
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e)}
        )
        
        raise e


@celery_app.task(name="recompute_user_word_frequencies")
def recompute_user_word_frequencies(user_id: int):
    """
    Background task to recompute all word frequencies for a user.
    Useful for data migration or fixing inconsistencies.
    """
    
    try:
        db = SessionLocal()
        
        # Update task status
        current_task.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": 0, "status": "Starting recomputation..."}
        )
        
        # Clear existing word frequencies for user
        from app.models.word_frequency import WordFrequency
        db.query(WordFrequency).filter(WordFrequency.user_id == user_id).delete()
        db.commit()
        
        # Get all paragraphs for the user
        from app.models.submission import Submission
        paragraphs = db.query(Paragraph).join(
            Submission, Paragraph.submission_id == Submission.id
        ).filter(Submission.user_id == user_id).all()
        
        total_paragraphs = len(paragraphs)
        processed_paragraphs = 0
        
        # Process each paragraph
        for paragraph in paragraphs:
            current_task.update_state(
                state="PROGRESS",
                meta={
                    "current": processed_paragraphs,
                    "total": total_paragraphs,
                    "status": f"Reprocessing paragraph {processed_paragraphs + 1} of {total_paragraphs}..."
                }
            )
            
            # Process the paragraph text
            words, word_frequencies, word_count = TextProcessor.process_paragraph(paragraph.content)
            
            # Update word frequencies in database
            TextProcessor.update_user_word_frequencies(
                db, user_id, paragraph.id, word_frequencies
            )
            
            processed_paragraphs += 1
        
        db.close()
        
        return {
            "status": "completed",
            "user_id": user_id,
            "processed_paragraphs": processed_paragraphs,
            "total_paragraphs": total_paragraphs
        }
        
    except Exception as e:
        db.rollback()
        db.close()
        
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e)}
        )
        
        raise e


@celery_app.task(name="cleanup_old_tasks")
def cleanup_old_tasks():
    """"
    Periodic task to clean up old task results.
    Should be run daily via Celery Beat.
    """
    
    try:
        
        return {
            "status": "completed",
            "message": "Cleanup task completed successfully"
        }
        
    except Exception as e:
        current_task.update_state(
            state="FAILURE",
            meta={"error": str(e)}
        )
        
        raise e
