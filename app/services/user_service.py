from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password


class UserService:
    """Service for user-related operations."""
    
    #  Helper method to reduce duplication
    @staticmethod
    def _get_user_or_404(db: Session, user_id: int) -> User:
        """Get user by ID or raise 404 exception."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
    
    #  Helper method for duplicate checking
    @staticmethod
    def _check_duplicate_user(db: Session, username: str, email: str, exclude_id: Optional[int] = None):
        """Check for duplicate username or email."""
        username_query = db.query(User).filter(User.username == username)
        email_query = db.query(User).filter(User.email == email)
        
        if exclude_id:
            username_query = username_query.filter(User.id != exclude_id)
            email_query = email_query.filter(User.id != exclude_id)
        
        if username_query.first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        
        if email_query.first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """Create a new user."""
        # ✅ FIXED: Use helper method
        UserService._check_duplicate_user(db, user_create.username, user_create.email)
        
        hashed_password = get_password_hash(user_create.password)
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            hashed_password=hashed_password
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate a user by username and password."""
        user = db.query(User).filter(User.username == username).first()
        
        if not user or not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """Get user by username."""
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def update_user(db: Session, user_id: int, user_update: UserUpdate) -> User:
        """Update user information."""
        # Use helper method
        user = UserService._get_user_or_404(db, user_id)
        
        # Check for duplicates if username/email being updated
        update_data = user_update.dict(exclude_unset=True)
        if 'username' in update_data or 'email' in update_data:
            new_username = update_data.get('username', user.username)
            new_email = update_data.get('email', user.email)
            UserService._check_duplicate_user(db, new_username, new_email, exclude_id=user_id)
        
        # Update fields
        for field, value in update_data.items():
            setattr(user, field, value)
        
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """Delete a user."""
        try:
            user = UserService._get_user_or_404(db, user_id)
            db.delete(user)
            db.commit()
            return True
        except HTTPException:
            return False
