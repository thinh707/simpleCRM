from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional, List
from backend.models.customer import (
    Customer, CustomerCreate, CustomerUpdate, CustomerTransfer,
    CustomerTransferHistory, IndustryGroup
)
from backend.models.user import User, UserRole
from backend.utils.auth import get_current_user, get_current_manager
from backend.database.connection import get_supabase_client

router = APIRouter()

@router.post("/create")
async def create_customer_new(customer: CustomerCreate):
    try:
        supabase = get_supabase_client()

        # Check for duplicate tax code
        existing_customer = supabase.table("customers").select("id").eq("tax_code", customer.tax_code).execute()
        if existing_customer.data:
            return {"error": "Tax code already exists", "status": "error"}

        customer_data = customer.dict()
        # Skip assigned_sale_id for now
        customer_data.pop('assigned_sale_id', None)

        # Convert date objects to strings for Supabase
        if customer_data.get('registration_date'):
            customer_data['registration_date'] = customer_data['registration_date'].isoformat()

        response = supabase.table("customers").insert(customer_data).execute()

        if not response.data:
            return {"error": "Failed to create customer", "status": "error"}

        customer_id = response.data[0]["id"]

        with open("D:\\crm_v2\\debug_api.log", "a", encoding="utf-8") as f:
            f.write(f"SUCCESS: Created customer ID {customer_id}\n")
            f.flush()

        return {"id": customer_id, "message": "Customer created successfully", "status": "success"}

    except Exception as e:
        with open("D:\\crm_v2\\debug_api.log", "a", encoding="utf-8") as f:
            f.write(f"ERROR: {str(e)}\n")
            f.flush()
        return {"error": str(e), "status": "error"}

@router.post("/add")
async def create_customer(customer: CustomerCreate, current_user: User = Depends(get_current_user)):
    try:
        supabase = get_supabase_client()

        # Check for duplicate tax code
        existing_customer = supabase.table("customers").select("id").eq("tax_code", customer.tax_code).execute()
        if existing_customer.data:
            raise HTTPException(status_code=400, detail="Tax code already exists")

        customer_data = customer.dict()
        # Skip assigned_sale_id for now
        customer_data.pop('assigned_sale_id', None)

        # Convert date objects to strings for Supabase
        if customer_data.get('registration_date'):
            customer_data['registration_date'] = customer_data['registration_date'].isoformat()

        response = supabase.table("customers").insert(customer_data).execute()

        if not response.data:
            raise HTTPException(status_code=400, detail="Failed to create customer")

        # Get customer with sale name
        customer_id = response.data[0]["id"]

        with open("D:\\crm_v2\\debug_api.log", "a", encoding="utf-8") as f:
            f.write(f"SUCCESS: Created customer ID {customer_id}\n")
            f.flush()

        # Return simple response for now
        return {"id": customer_id, "message": "Customer created successfully"}

    except Exception as e:
        with open("D:\\crm_v2\\debug_api.log", "a", encoding="utf-8") as f:
            f.write(f"ERROR: {str(e)}\n")
            f.flush()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[Customer])
async def get_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    industry: Optional[IndustryGroup] = Query(None),
    sale_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Build query
    query = supabase.table("customers").select("""
        *,
        users!customers_assigned_sale_id_fkey(display_name)
    """)

    # Role-based filtering
    if current_user.role == UserRole.SALE:
        query = query.eq("assigned_sale_id", current_user.id)
    elif sale_id:
        query = query.eq("assigned_sale_id", sale_id)

    # Apply filters
    if industry:
        query = query.eq("industry_group", industry.value)

    if search:
        # Search in multiple fields
        query = query.or_(f"company_name.ilike.%{search}%,tax_code.ilike.%{search}%,contact_person.ilike.%{search}%,product.ilike.%{search}%")

    # Apply pagination
    query = query.range(skip, skip + limit - 1)

    response = query.execute()

    customers = []
    for customer_data in response.data:
        sale_info = customer_data.pop("users", None)
        customer = Customer(**customer_data)
        if sale_info:
            customer.assigned_sale_name = sale_info["display_name"]
        customers.append(customer)

    return customers

@router.get("/check-tax-code/{tax_code}")
async def check_tax_code_duplicate(tax_code: str):
    supabase = get_supabase_client()
    response = supabase.table("customers").select("id, company_name").eq("tax_code", tax_code).execute()

    if response.data:
        return {"exists": True, "customer": response.data[0]}
    return {"exists": False}

@router.get("/{customer_id}", response_model=Customer)
async def get_customer(
    customer_id: int,
    current_user: User = Depends(get_current_user)
):
    customer = await get_customer_with_sale_info(customer_id)

    # Check permissions
    if current_user.role == UserRole.SALE and customer.assigned_sale_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this customer")

    return customer

@router.put("/{customer_id}", response_model=Customer)
async def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if customer exists and user has permission
    existing_customer = await get_customer_with_sale_info(customer_id)
    if current_user.role == UserRole.SALE and existing_customer.assigned_sale_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this customer")

    # Prepare update data
    update_data = {}
    for k, v in customer_update.dict(exclude_unset=True).items():
        # Allow null values for assigned_sale_id to support unassignment
        if k == "assigned_sale_id" or v is not None:
            update_data[k] = v

    if update_data:
        # Handle date serialization for database
        if "registration_date" in update_data:
            registration_date_value = update_data["registration_date"]
            if hasattr(registration_date_value, 'isoformat'):
                update_data["registration_date"] = registration_date_value.isoformat()

        update_data["updated_at"] = "now()"
        response = supabase.table("customers").update(update_data).eq("id", customer_id).execute()

        if not response.data:
            raise HTTPException(status_code=400, detail="Failed to update customer")

    return await get_customer_with_sale_info(customer_id)

@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: int,
    current_manager: User = Depends(get_current_manager)
):
    supabase = get_supabase_client()

    # Delete related activities first
    supabase.table("customer_activities").delete().eq("customer_id", customer_id).execute()

    # Delete related transfers
    supabase.table("customer_transfers").delete().eq("customer_id", customer_id).execute()

    # Delete customer
    response = supabase.table("customers").delete().eq("id", customer_id).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {"message": "Customer deleted successfully"}

@router.post("/{customer_id}/transfer")
async def transfer_customer(
    customer_id: int,
    transfer: CustomerTransfer,
    current_manager: User = Depends(get_current_manager)
):
    supabase = get_supabase_client()

    # Check if customer exists
    customer_response = supabase.table("customers").select("assigned_sale_id").eq("id", customer_id).execute()
    if not customer_response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    current_sale_id = customer_response.data[0]["assigned_sale_id"]

    # Record transfer history
    transfer_data = {
        "customer_id": customer_id,
        "from_sale_id": current_sale_id,
        "to_sale_id": transfer.to_sale_id,
        "transferred_by": current_manager.id,
        "transfer_reason": transfer.transfer_reason
    }

    supabase.table("customer_transfers").insert(transfer_data).execute()

    # Update customer assignment
    supabase.table("customers").update({
        "assigned_sale_id": transfer.to_sale_id,
        "updated_at": "now()"
    }).eq("id", customer_id).execute()

    # Create notifications
    if current_sale_id:
        # Notify old sale
        supabase.table("notifications").insert({
            "user_id": current_sale_id,
            "title": "Customer Transferred",
            "message": f"Customer has been transferred from you",
            "notification_type": "transfer_out"
        }).execute()

    # Notify new sale
    supabase.table("notifications").insert({
        "user_id": transfer.to_sale_id,
        "title": "New Customer Assigned",
        "message": f"A new customer has been assigned to you",
        "notification_type": "transfer_in"
    }).execute()

    return {"message": "Customer transferred successfully"}

@router.get("/{customer_id}/transfer-history", response_model=List[CustomerTransferHistory])
async def get_customer_transfer_history(
    customer_id: int,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    # Check if customer exists and user has permission to view
    customer = await get_customer_with_sale_info(customer_id)
    if current_user.role == UserRole.SALE and customer.assigned_sale_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this customer")

    response = supabase.table("customer_transfers").select("""
        *,
        from_sale:users!customer_transfers_from_sale_id_fkey(display_name),
        to_sale:users!customer_transfers_to_sale_id_fkey(display_name),
        transferred_by_user:users!customer_transfers_transferred_by_fkey(display_name)
    """).eq("customer_id", customer_id).order("transfer_date", desc=True).execute()

    transfers = []
    for transfer_data in response.data:
        from_sale = transfer_data.pop("from_sale", None)
        to_sale = transfer_data.pop("to_sale", None)
        transferred_by_user = transfer_data.pop("transferred_by_user", None)

        transfer = CustomerTransferHistory(**transfer_data)
        if from_sale:
            transfer.from_sale_name = from_sale["display_name"]
        if to_sale:
            transfer.to_sale_name = to_sale["display_name"]
        if transferred_by_user:
            transfer.transferred_by_name = transferred_by_user["display_name"]

        transfers.append(transfer)

    return transfers

async def get_customer_with_sale_info(customer_id: int) -> Customer:
    supabase = get_supabase_client()

    response = supabase.table("customers").select("""
        *,
        users!customers_assigned_sale_id_fkey(display_name)
    """).eq("id", customer_id).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Customer not found")

    customer_data = response.data[0]
    sale_info = customer_data.pop("users", None)
    customer = Customer(**customer_data)

    if sale_info:
        customer.assigned_sale_name = sale_info["display_name"]

    return customer