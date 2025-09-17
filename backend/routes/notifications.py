from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from backend.models.notification import Notification, NotificationCreate
from backend.models.user import User
from backend.utils.auth import get_current_user
from backend.database.connection import get_supabase_client

router = APIRouter()

@router.get("/", response_model=List[Notification])
async def get_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    unread_only: bool = Query(False),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    query = supabase.table("notifications").select("*").eq("user_id", current_user.id)

    if unread_only:
        query = query.eq("is_read", False)

    query = query.order("created_at", desc=True).range(skip, skip + limit - 1)

    response = query.execute()

    return [Notification(**notification) for notification in response.data]

@router.get("/unread-count")
async def get_unread_count(current_user: User = Depends(get_current_user)):
    supabase = get_supabase_client()

    response = supabase.table("notifications").select("id", count="exact").eq("user_id", current_user.id).eq("is_read", False).execute()

    return {"unread_count": response.count}

@router.put("/{notification_id}/mark-read")
async def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if notification belongs to current user
    notification_response = supabase.table("notifications").select("user_id").eq("id", notification_id).execute()

    if not notification_response.data:
        raise HTTPException(status_code=404, detail="Notification not found")

    if notification_response.data[0]["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to modify this notification")

    # Mark as read
    response = supabase.table("notifications").update({"is_read": True}).eq("id", notification_id).execute()

    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to mark notification as read")

    return {"message": "Notification marked as read"}

@router.put("/mark-all-read")
async def mark_all_notifications_read(current_user: User = Depends(get_current_user)):
    supabase = get_supabase_client()

    response = supabase.table("notifications").update({"is_read": True}).eq("user_id", current_user.id).eq("is_read", False).execute()

    return {"message": f"Marked {len(response.data) if response.data else 0} notifications as read"}

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if notification belongs to current user
    notification_response = supabase.table("notifications").select("user_id").eq("id", notification_id).execute()

    if not notification_response.data:
        raise HTTPException(status_code=404, detail="Notification not found")

    if notification_response.data[0]["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this notification")

    # Delete notification
    response = supabase.table("notifications").delete().eq("id", notification_id).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"message": "Notification deleted successfully"}

@router.post("/send", response_model=Notification)
async def send_notification(
    notification: NotificationCreate,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # For now, only allow managers to send notifications
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Manager access required")

    response = supabase.table("notifications").insert(notification.dict()).execute()

    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to send notification")

    return Notification(**response.data[0])