from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.auth import get_current_user, get_optional_user
from ..core.database import get_db
from ..models import User, UserRole, Feedback
from ..schemas.feedback import FeedbackCreate, FeedbackOut, FeedbackUpdate, FeedbackAdminOut
from ..services.email_service import EmailService

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("/submit", response_model=FeedbackOut)
def submit_feedback(
    feedback_data: FeedbackCreate,
    db: Session = Depends(get_db)
):
    """Submit feedback to the system (no authentication required)"""

    # Create feedback entry
    feedback = Feedback(
        user_id=None,  # No user association for anonymous feedback
        name=feedback_data.name,
        email=feedback_data.email,
        subject=feedback_data.subject,
        message=feedback_data.message,
        feedback_type=feedback_data.feedback_type,
        status="new",
        priority="normal"
    )

    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    # Send email notification to author
    EmailService.send_feedback_notification(
        feedback_name=feedback_data.name,
        feedback_email=feedback_data.email,
        feedback_subject=feedback_data.subject,
        feedback_message=feedback_data.message,
        feedback_type=feedback_data.feedback_type,
        recipient_email="sun.guanqun@hmc.edu.cn"
    )

    return feedback


@router.get("/", response_model=list[FeedbackAdminOut])
def get_feedback_list(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of feedback (admin only)"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can view feedback"
        )

    feedback_list = db.query(Feedback).order_by(Feedback.created_at.desc()).all()

    # Format response with user info
    formatted_feedback = []
    for feedback in feedback_list:
        feedback_data = FeedbackAdminOut.from_orm(feedback)
        if feedback.user:
            feedback_data.user_name = feedback.user.full_name or feedback.user.username
            feedback_data.user_email = feedback.user.email
        formatted_feedback.append(feedback_data)

    return formatted_feedback


@router.get("/{feedback_id}", response_model=FeedbackAdminOut)
def get_feedback(
    feedback_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get specific feedback (admin only)"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can view feedback"
        )

    feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )

    feedback_data = FeedbackAdminOut.from_orm(feedback)
    if feedback.user:
        feedback_data.user_name = feedback.user.full_name or feedback.user.username
        feedback_data.user_email = feedback.user.email

    return feedback_data


@router.put("/{feedback_id}", response_model=FeedbackAdminOut)
def update_feedback(
    feedback_id: int,
    update_data: FeedbackUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update feedback status (admin only)"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can update feedback"
        )

    feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )

    # Update fields
    if update_data.status:
        feedback.status = update_data.status
    if update_data.priority:
        feedback.priority = update_data.priority

    db.commit()
    db.refresh(feedback)

    feedback_data = FeedbackAdminOut.from_orm(feedback)
    if feedback.user:
        feedback_data.user_name = feedback.user.full_name or feedback.user.username
        feedback_data.user_email = feedback.user.email

    return feedback_data