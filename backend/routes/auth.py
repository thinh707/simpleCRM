from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from backend.models.user import UserLogin, Token, User, UserCreate, UserUpdate
from backend.utils.auth import authenticate_user, create_access_token, get_current_user, get_current_manager, ACCESS_TOKEN_EXPIRE_MINUTES
from backend.database.connection import get_supabase_client

router = APIRouter()

@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin):
    user = authenticate_user(user_credentials.username, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer", user=user)

@router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=User)
async def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user)
):
    supabase = get_supabase_client()

    update_data = {}
    if user_update.display_name is not None:
        update_data["display_name"] = user_update.display_name
    if user_update.password is not None:
        update_data["password"] = user_update.password

    if update_data:
        update_data["updated_at"] = "now()"
        response = supabase.table("users").update(update_data).eq("id", current_user.id).execute()

        if not response.data:
            raise HTTPException(status_code=400, detail="Failed to update user")

        return User(**response.data[0])

    return current_user

@router.post("/create-user", response_model=User)
async def create_user(
    user_create: UserCreate,
    current_manager: User = Depends(get_current_manager)
):
    supabase = get_supabase_client()

    # Check if username already exists
    existing_user = supabase.table("users").select("id").eq("username", user_create.username).execute()
    if existing_user.data:
        raise HTTPException(status_code=400, detail="Username already exists")

    user_data = user_create.dict()
    response = supabase.table("users").insert(user_data).execute()

    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to create user")

    return User(**response.data[0])

@router.get("/users", response_model=list[User])
async def get_all_users(current_manager: User = Depends(get_current_manager)):
    supabase = get_supabase_client()
    response = supabase.table("users").select("*").execute()
    return [User(**user) for user in response.data]