from sqlalchemy.orm import Session
from app.db.models import Notification, User
from app.notifications.email_service import send_email
from app.notifications.websockets import manager
import asyncio

def create_and_send_notification(db: Session, user_id: int, notification_type: str, message: str):
    # 1. Save to Database
    db_notification = Notification(
        user_id=user_id,
        type=notification_type,
        message=message,
        read_status="unread"
    )
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)

    # 2. Get User Email for Email Notification
    user = db.query(User).filter(User.id == user_id).first()
    if user and user.email:
        # Determine subject based on type
        subject = "Update from Smart E-Commerce Platform"
        if notification_type == "Order confirmed":
            subject = "Order Confirmation"
        elif notification_type == "Payment successful":
            subject = "Payment Successful"
        elif notification_type == "Order shipped":
            subject = "Your Order has Shipped"
        elif notification_type == "Return approved":
            subject = "Return Request Approved"
        elif notification_type == "Return rejected":
            subject = "Return Request Rejected"
        elif notification_type == "Refund completed":
            subject = "Refund Completed Successfully"
            
        send_email(to_email=user.email, subject=subject, body=message)

    # 3. Send WebSocket Update (Real-Time)
    ws_message = {
        "id": db_notification.id,
        "type": notification_type,
        "message": message,
        "timestamp": db_notification.timestamp.isoformat(),
        "read_status": "unread"
    }
    
    # Run the async broadcast in the current event loop
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(manager.send_personal_message(ws_message, user_id))
    except RuntimeError:
        # If no running event loop, we can't easily push to websocket synchronously.
        # This typically happens if called from a fully synchronous background task without loop.
        pass

    return db_notification
