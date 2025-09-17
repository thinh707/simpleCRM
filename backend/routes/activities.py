from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional, List
from datetime import datetime, date
from backend.models.activity import Activity, ActivityCreate, ActivityUpdate, ActivityType
from backend.models.user import User, UserRole
from backend.utils.auth import get_current_user
from backend.database.connection import get_supabase_client

router = APIRouter()

@router.post("/", response_model=Activity)
async def create_activity(
    activity: ActivityCreate,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if customer exists and user has permission
    customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", activity.customer_id).execute()
    if not customer_response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    customer = customer_response.data[0]

    # Check permissions
    if current_user.role == UserRole.SALE and customer["assigned_sale_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to add activities for this customer")

    activity_data = activity.dict()
    activity_data["created_by"] = current_user.id

    # Handle datetime conversion more carefully
    if activity_data.get("activity_date"):
        # Ensure activity_date is a string for database insertion
        activity_date_value = activity_data["activity_date"]
        if isinstance(activity_date_value, datetime):
            activity_data["activity_date"] = activity_date_value.isoformat()
        else:
            # It's already a string, use as is
            pass
    else:
        activity_data["activity_date"] = datetime.utcnow().isoformat()

    response = supabase.table("customer_activities").insert(activity_data).execute()

    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to create activity")

    return await get_activity_with_details(response.data[0]["id"])

@router.get("/", response_model=List[Activity])
async def get_activities(
    customer_id: Optional[int] = Query(None),
    activity_type: Optional[ActivityType] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Build query
    query = supabase.table("customer_activities").select("""
        *,
        users!customer_activities_created_by_fkey(display_name),
        customers!customer_activities_customer_id_fkey(company_name, assigned_sale_id)
    """)

    # Role-based filtering
    if current_user.role == UserRole.SALE:
        # Sale can only see activities for their customers
        customer_ids_response = supabase.table("customers").select("id").eq("assigned_sale_id", current_user.id).execute()
        customer_ids = [c["id"] for c in customer_ids_response.data]
        if customer_ids:
            query = query.in_("customer_id", customer_ids)
        else:
            return []  # No customers assigned

    # Apply filters
    if customer_id:
        # Additional check for customer access
        if current_user.role == UserRole.SALE:
            customer_check = supabase.table("customers").select("assigned_sale_id").eq("id", customer_id).execute()
            if not customer_check.data or customer_check.data[0]["assigned_sale_id"] != current_user.id:
                raise HTTPException(status_code=403, detail="Not authorized to view activities for this customer")

        query = query.eq("customer_id", customer_id)

    if activity_type:
        query = query.eq("activity_type", activity_type.value)

    if start_date:
        query = query.gte("activity_date", start_date.isoformat())

    if end_date:
        query = query.lte("activity_date", end_date.isoformat())

    # Order by activity date (most recent first)
    query = query.order("activity_date", desc=True)

    # Apply pagination
    query = query.range(skip, skip + limit - 1)

    response = query.execute()

    activities = []
    for activity_data in response.data:
        user_info = activity_data.pop("users", None)
        customer_info = activity_data.pop("customers", None)

        activity = Activity(**activity_data)
        if user_info:
            activity.created_by_name = user_info["display_name"]
        if customer_info:
            activity.customer_company_name = customer_info["company_name"]

        activities.append(activity)

    return activities

@router.get("/{activity_id}", response_model=Activity)
async def get_activity(
    activity_id: int,
    current_user: User = Depends(get_current_user)
):
    activity = await get_activity_with_details(activity_id)

    # Check permissions
    if current_user.role == UserRole.SALE:
        customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", activity.customer_id).execute()
        if not customer_response.data or customer_response.data[0]["assigned_sale_id"] != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this activity")

    return activity

@router.put("/{activity_id}", response_model=Activity)
async def update_activity(
    activity_id: int,
    activity_update: ActivityUpdate,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Get existing activity
    existing_activity_response = supabase.table("customer_activities").select("customer_id, created_by").eq("id", activity_id).execute()
    if not existing_activity_response.data:
        raise HTTPException(status_code=404, detail="Activity not found")

    existing_activity = existing_activity_response.data[0]

    # Check permissions
    if current_user.role == UserRole.SALE:
        # Sale can only edit their own activities for their customers
        if existing_activity["created_by"] != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to edit this activity")

        customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", existing_activity["customer_id"]).execute()
        if not customer_response.data or customer_response.data[0]["assigned_sale_id"] != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to edit activities for this customer")

    # Prepare update data
    update_data = {k: v for k, v in activity_update.dict(exclude_unset=True).items() if v is not None}

    if update_data:
        response = supabase.table("customer_activities").update(update_data).eq("id", activity_id).execute()

        if not response.data:
            raise HTTPException(status_code=400, detail="Failed to update activity")

    return await get_activity_with_details(activity_id)

@router.delete("/{activity_id}")
async def delete_activity(
    activity_id: int,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Get existing activity
    existing_activity_response = supabase.table("customer_activities").select("customer_id, created_by").eq("id", activity_id).execute()
    if not existing_activity_response.data:
        raise HTTPException(status_code=404, detail="Activity not found")

    existing_activity = existing_activity_response.data[0]

    # Check permissions
    if current_user.role == UserRole.SALE:
        # Sale can only delete their own activities
        if existing_activity["created_by"] != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this activity")

        customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", existing_activity["customer_id"]).execute()
        if not customer_response.data or customer_response.data[0]["assigned_sale_id"] != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to delete activities for this customer")

    response = supabase.table("customer_activities").delete().eq("id", activity_id).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Activity not found")

    return {"message": "Activity deleted successfully"}

@router.get("/customer/{customer_id}", response_model=List[Activity])
async def get_customer_activities(
    customer_id: int,
    limit: Optional[int] = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if customer exists and user has permission
    customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", customer_id).execute()
    if not customer_response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    customer = customer_response.data[0]

    # Check permissions
    if current_user.role == UserRole.SALE and customer["assigned_sale_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view activities for this customer")

    response = supabase.table("customer_activities").select("""
        *,
        users!customer_activities_created_by_fkey(display_name),
        customers!customer_activities_customer_id_fkey(company_name)
    """).eq("customer_id", customer_id).order("activity_date", desc=True).limit(limit).execute()

    activities = []
    for activity_data in response.data:
        user_info = activity_data.pop("users", None)
        customer_info = activity_data.pop("customers", None)

        activity = Activity(**activity_data)
        if user_info:
            activity.created_by_name = user_info["display_name"]
        if customer_info:
            activity.customer_company_name = customer_info["company_name"]

        activities.append(activity)

    return activities

@router.get("/stats/customer/{customer_id}")
async def get_customer_activity_stats(
    customer_id: int,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if customer exists and user has permission
    customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", customer_id).execute()
    if not customer_response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    customer = customer_response.data[0]

    # Check permissions
    if current_user.role == UserRole.SALE and customer["assigned_sale_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view activities for this customer")

    # Get total activities count
    total_response = supabase.table("customer_activities").select("id", count="exact").eq("customer_id", customer_id).execute()
    total_activities = total_response.count or 0

    # Get this month's activities count
    from datetime import datetime, timezone
    start_of_month = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    this_month_response = supabase.table("customer_activities").select("id", count="exact").eq("customer_id", customer_id).gte("activity_date", start_of_month.isoformat()).execute()
    this_month_activities = this_month_response.count or 0

    # Get last activity date
    last_activity_response = supabase.table("customer_activities").select("activity_date").eq("customer_id", customer_id).order("activity_date", desc=True).limit(1).execute()
    last_activity_date = None
    if last_activity_response.data:
        last_activity_date = last_activity_response.data[0]["activity_date"]

    return {
        "total_activities": total_activities,
        "this_month_activities": this_month_activities,
        "last_activity_date": last_activity_date
    }

@router.get("/customer/{customer_id}/timeline", response_model=List[Activity])
async def get_customer_activity_timeline(
    customer_id: int,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if customer exists and user has permission
    customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", customer_id).execute()
    if not customer_response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    customer = customer_response.data[0]

    # Check permissions
    if current_user.role == UserRole.SALE and customer["assigned_sale_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view activities for this customer")

    response = supabase.table("customer_activities").select("""
        *,
        users!customer_activities_created_by_fkey(display_name),
        customers!customer_activities_customer_id_fkey(company_name)
    """).eq("customer_id", customer_id).order("activity_date", desc=True).execute()

    activities = []
    for activity_data in response.data:
        user_info = activity_data.pop("users", None)
        customer_info = activity_data.pop("customers", None)

        activity = Activity(**activity_data)
        if user_info:
            activity.created_by_name = user_info["display_name"]
        if customer_info:
            activity.customer_company_name = customer_info["company_name"]

        activities.append(activity)

    return activities

async def get_activity_with_details(activity_id: int) -> Activity:
    supabase = get_supabase_client()

    response = supabase.table("customer_activities").select("""
        *,
        users!customer_activities_created_by_fkey(display_name),
        customers!customer_activities_customer_id_fkey(company_name)
    """).eq("id", activity_id).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity_data = response.data[0]
    user_info = activity_data.pop("users", None)
    customer_info = activity_data.pop("customers", None)

    activity = Activity(**activity_data)
    if user_info:
        activity.created_by_name = user_info["display_name"]
    if customer_info:
        activity.customer_company_name = customer_info["company_name"]

    return activity