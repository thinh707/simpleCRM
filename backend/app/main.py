from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from backend.routes import auth, customers, dashboard, activities, notifications, frontend
import os

app = FastAPI(title="SimpleCRM", version="1.0.0")

@app.get("/test-debug")
async def test_debug():
    print("DEBUG TEST ENDPOINT CALLED")
    return {"message": "Debug test working", "status": "success"}

@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"=== REQUEST: {request.method} {request.url} ===")
    print(f"Headers: {dict(request.headers)}")
    response = await call_next(request)
    print(f"=== RESPONSE: {response.status_code} ===")
    return response

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend/templates")

app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(customers.router, prefix="/api/customers", tags=["customers"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(activities.router, prefix="/api/activities", tags=["activities"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
app.include_router(frontend.router, tags=["frontend"])

