from app.tasks.celery_app import celery_app
from app.tasks.text_processing import (
    process_submission_word_frequencies,
    recompute_user_word_frequencies,
    cleanup_old_tasks
)

__all__ = [
    "celery_app",
    "process_submission_word_frequencies", 
    "recompute_user_word_frequencies",
    "cleanup_old_tasks"
]
