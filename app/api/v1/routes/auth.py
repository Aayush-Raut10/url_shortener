from fastapi import APIRouter, Depends, status, HTTPException, Response
from app.schemas import UserCreate, UserOut, UserLogin
from app.models import User
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.security import(
    get_password_hash, 
    verify_password,
    create_access_token,
    verify_access_token
)

auth_router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])

@auth_router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> UserOut:
    
    existing = await db.scalar(select(User).where(User.email == payload.email))

    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

    new_user = User(
            email=payload.email, 
            hashed_password=get_password_hash(payload.password)
        )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user



@auth_router.post("/login")
async def login(
    response: Response,
    payload: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    db_user = await db.scalar(select(User).where(User.email == payload.email))

    if not db_user or not verify_password(payload.password, db_user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")


    access_token = create_access_token(db_user.id)

    # Set access token in cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,       # True in production with HTTPS
        samesite="lax",
        max_age=30 * 60,
        path="/"
    )

    return {
        "message": "Login successful"
    }