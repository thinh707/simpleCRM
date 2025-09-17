from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from backend.models.user import User, UserRole
from backend.utils.auth import get_current_user
from backend.database.connection import get_supabase_client
from backend.models.customer import IndustryGroup
# import pandas as pd
# from io import BytesIO
from fastapi.responses import Response
import json

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Default to current month if no dates provided
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()

    stats = {}

    if current_user.role == UserRole.MANAGER:
        # Manager sees all system stats
        stats = await get_manager_stats(supabase, start_date, end_date)
    else:
        # Sale sees only their stats
        stats = await get_sale_stats(supabase, current_user.id, start_date, end_date)

    return stats

@router.get("/customers-by-industry")
async def get_customers_by_industry(current_user: User = Depends(get_current_user)):
    supabase = get_supabase_client()

    query = supabase.table("customers").select("industry_group")

    if current_user.role == UserRole.SALE:
        query = query.eq("assigned_sale_id", current_user.id)

    response = query.execute()

    # Count by industry
    industry_counts = {}
    for customer in response.data:
        industry = customer["industry_group"]
        industry_counts[industry] = industry_counts.get(industry, 0) + 1

    return industry_counts

@router.get("/customers-by-sale")
async def get_customers_by_sale(current_manager: User = Depends(get_current_user)):
    if current_manager.role != UserRole.MANAGER:
        raise HTTPException(status_code=403, detail="Manager access required")

    supabase = get_supabase_client()

    response = supabase.table("customers").select("""
        assigned_sale_id,
        users!customers_assigned_sale_id_fkey(display_name)
    """).execute()

    # Count by sale
    sale_counts = {}
    for customer in response.data:
        sale_info = customer.get("users")
        sale_name = sale_info["display_name"] if sale_info else "Unassigned"
        sale_counts[sale_name] = sale_counts.get(sale_name, 0) + 1

    return sale_counts

@router.get("/recent-activities")
async def get_recent_activities(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    query = supabase.table("customer_activities").select("""
        *,
        users!customer_activities_created_by_fkey(display_name),
        customers!customer_activities_customer_id_fkey(company_name, assigned_sale_id)
    """)

    if current_user.role == UserRole.SALE:
        # Sale sees only activities for their customers
        customer_ids_response = supabase.table("customers").select("id").eq("assigned_sale_id", current_user.id).execute()
        customer_ids = [c["id"] for c in customer_ids_response.data]
        if customer_ids:
            query = query.in_("customer_id", customer_ids)
        else:
            return []

    response = query.order("activity_date", desc=True).limit(limit).execute()

    activities = []
    for activity_data in response.data:
        user_info = activity_data.get("users", {})
        customer_info = activity_data.get("customers", {})

        activities.append({
            "id": activity_data["id"],
            "activity_type": activity_data["activity_type"],
            "description": activity_data["description"],
            "activity_date": activity_data["activity_date"],
            "created_by_name": user_info.get("display_name", "Unknown"),
            "customer_company_name": customer_info.get("company_name", "Unknown")
        })

    return activities

@router.get("/performance-metrics")
async def get_performance_metrics(
    period: str = Query("month", regex="^(week|month|quarter|year)$"),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Calculate period start date
    end_date = datetime.now().date()
    if period == "week":
        start_date = end_date - timedelta(days=7)
    elif period == "month":
        start_date = end_date.replace(day=1)
    elif period == "quarter":
        quarter_start_month = ((end_date.month - 1) // 3) * 3 + 1
        start_date = end_date.replace(month=quarter_start_month, day=1)
    else:  # year
        start_date = end_date.replace(month=1, day=1)

    metrics = {}

    if current_user.role == UserRole.MANAGER:
        # Get all sales performance
        sales_response = supabase.table("users").select("id, display_name").eq("role", "sale").execute()

        sales_metrics = []
        for sale in sales_response.data:
            sale_metrics = await get_sale_performance(supabase, sale["id"], start_date, end_date)
            sale_metrics["sale_name"] = sale["display_name"]
            sales_metrics.append(sale_metrics)

        metrics["sales_performance"] = sales_metrics
        metrics["total_metrics"] = await get_sale_performance(supabase, None, start_date, end_date)

    else:
        # Individual sale performance
        metrics = await get_sale_performance(supabase, current_user.id, start_date, end_date)

    return metrics

@router.get("/export/customers")
async def export_customers(
    format: str = Query("json", regex="^(json|csv)$"),
    industry: Optional[IndustryGroup] = Query(None),
    sale_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    query = supabase.table("customers").select("""
        *,
        users!customers_assigned_sale_id_fkey(display_name)
    """)

    # Apply role-based filtering
    if current_user.role == UserRole.SALE:
        query = query.eq("assigned_sale_id", current_user.id)
    elif sale_id:
        query = query.eq("assigned_sale_id", sale_id)

    if industry:
        query = query.eq("industry_group", industry.value)

    response = query.execute()

    # Prepare data for export
    export_data = []
    for customer in response.data:
        sale_info = customer.get("users", {})
        export_data.append({
            "Tax Code": customer["tax_code"],
            "Company Name": customer["company_name"] or "",
            "Contact Person": customer["contact_person"] or "",
            "Phone": customer["phone"] or "",
            "Email": customer["email"] or "",
            "Address": customer["address"] or "",
            "Product": customer["product"],
            "Registration Date": customer["registration_date"],
            "Industry Group": customer["industry_group"],
            "Assigned Sale": sale_info.get("display_name", "Unassigned"),
            "Notes": customer["notes"] or "",
            "Created Date": customer["created_at"][:10]  # Just date part
        })

    if format == "json":
        return export_data
    else:
        # Simple CSV export
        import csv
        from io import StringIO

        output = StringIO()
        if export_data:
            writer = csv.DictWriter(output, fieldnames=export_data[0].keys())
            writer.writeheader()
            writer.writerows(export_data)

        csv_content = output.getvalue()

        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=customers_{datetime.now().strftime('%Y%m%d')}.csv"}
        )

async def get_manager_stats(supabase, start_date: date, end_date: date) -> Dict[str, Any]:
    # Total customers
    total_customers_response = supabase.table("customers").select("id", count="exact").execute()
    total_customers = total_customers_response.count

    # New customers in period
    new_customers_response = supabase.table("customers").select("id", count="exact").gte("created_at", start_date.isoformat()).lte("created_at", end_date.isoformat()).execute()
    new_customers = new_customers_response.count

    # Total activities in period
    activities_response = supabase.table("customer_activities").select("id", count="exact").gte("activity_date", start_date.isoformat()).lte("activity_date", end_date.isoformat()).execute()
    total_activities = activities_response.count

    # Customer transfers in period
    transfers_response = supabase.table("customer_transfers").select("id", count="exact").gte("transfer_date", start_date.isoformat()).lte("transfer_date", end_date.isoformat()).execute()
    total_transfers = transfers_response.count

    # Sales team stats
    sales_response = supabase.table("users").select("id", count="exact").eq("role", "sale").execute()
    total_sales = sales_response.count

    return {
        "total_customers": total_customers,
        "new_customers": new_customers,
        "total_activities": total_activities,
        "total_transfers": total_transfers,
        "total_sales": total_sales,
        "period": f"{start_date} to {end_date}"
    }

async def get_sale_stats(supabase, sale_id: int, start_date: date, end_date: date) -> Dict[str, Any]:
    # Total assigned customers
    total_customers_response = supabase.table("customers").select("id", count="exact").eq("assigned_sale_id", sale_id).execute()
    total_customers = total_customers_response.count

    # Activities in period
    activities_response = supabase.table("customer_activities").select("id", count="exact").eq("created_by", sale_id).gte("activity_date", start_date.isoformat()).lte("activity_date", end_date.isoformat()).execute()
    my_activities = activities_response.count

    # New customers assigned in period
    new_customers_response = supabase.table("customers").select("id", count="exact").eq("assigned_sale_id", sale_id).gte("created_at", start_date.isoformat()).lte("created_at", end_date.isoformat()).execute()
    new_customers = new_customers_response.count

    return {
        "total_customers": total_customers,
        "new_customers": new_customers,
        "my_activities": my_activities,
        "period": f"{start_date} to {end_date}"
    }

async def get_sale_performance(supabase, sale_id: Optional[int], start_date: date, end_date: date) -> Dict[str, Any]:
    base_filter = {}
    if sale_id:
        base_filter["assigned_sale_id"] = sale_id

    # Customer metrics
    customers_query = supabase.table("customers").select("id", count="exact")
    if sale_id:
        customers_query = customers_query.eq("assigned_sale_id", sale_id)
    total_customers = customers_query.execute().count

    # New customers in period
    new_customers_query = supabase.table("customers").select("id", count="exact").gte("created_at", start_date.isoformat()).lte("created_at", end_date.isoformat())
    if sale_id:
        new_customers_query = new_customers_query.eq("assigned_sale_id", sale_id)
    new_customers = new_customers_query.execute().count

    # Activities in period
    activities_query = supabase.table("customer_activities").select("id", count="exact").gte("activity_date", start_date.isoformat()).lte("activity_date", end_date.isoformat())
    if sale_id:
        activities_query = activities_query.eq("created_by", sale_id)
    activities_count = activities_query.execute().count

    return {
        "total_customers": total_customers,
        "new_customers": new_customers,
        "activities_count": activities_count,
        "period": f"{start_date} to {end_date}"
    }