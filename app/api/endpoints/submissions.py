from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.submission import Submission, SubmissionCreate, SubmissionUpdate, SubmissionList
from app.services.submission_service import SubmissionService

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("/", response_model=Submission, status_code=status.HTTP_201_CREATED)
async def create_submission(
    submission_create: SubmissionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new text submission with paragraphs."""
    submission = SubmissionService.create_submission(db, current_user.id, submission_create)
    return submission


@router.get("/", response_model=SubmissionList)
async def get_my_submissions(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's submissions with pagination."""
    skip = (page - 1) * size
    submissions, total = SubmissionService.get_user_submissions(db, current_user.id, skip, size)
    
    return SubmissionList(
        items=submissions,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size
    )


@router.get("/{submission_id}", response_model=Submission)
async def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific submission by ID."""
    submission = SubmissionService.get_submission_by_id(db, submission_id, current_user.id)
    return submission


@router.put("/{submission_id}", response_model=Submission)
async def update_submission(
    submission_id: int,
    submission_update: SubmissionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a submission's metadata."""
    submission = SubmissionService.update_submission(db, submission_id, current_user.id, submission_update)
    return submission


@router.delete("/{submission_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_submission(
    submission_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a submission."""
    success = SubmissionService.delete_submission(db, submission_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    return None
