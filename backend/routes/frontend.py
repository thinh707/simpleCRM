from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@router.get("/customers", response_class=HTMLResponse)
async def customers_page(request: Request):
    return templates.TemplateResponse("customers.html", {"request": request})

@router.get("/customers/add", response_class=HTMLResponse)
async def add_customer_page(request: Request):
    return templates.TemplateResponse("customer_form.html", {"request": request, "mode": "add"})

@router.get("/customers/{customer_id}/edit", response_class=HTMLResponse)
async def edit_customer_page(request: Request, customer_id: int):
    return templates.TemplateResponse("customer_form.html", {"request": request, "mode": "edit", "customer_id": customer_id})

@router.get("/customers/{customer_id}/view", response_class=HTMLResponse)
async def view_customer_page(request: Request, customer_id: int):
    return templates.TemplateResponse("customer_detail.html", {"request": request, "customer_id": customer_id})

@router.get("/activities", response_class=HTMLResponse)
async def activities_page(request: Request):
    return templates.TemplateResponse("activities.html", {"request": request})

@router.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    return templates.TemplateResponse("reports.html", {"request": request})

@router.get("/transfers", response_class=HTMLResponse)
async def transfers_page(request: Request):
    return templates.TemplateResponse("transfers.html", {"request": request})

@router.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    return templates.TemplateResponse("profile.html", {"request": request})

@router.get("/users", response_class=HTMLResponse)
async def users_page(request: Request):
    return templates.TemplateResponse("users.html", {"request": request})