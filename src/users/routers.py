import os
from datetime import timedelta

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from db.database import get_db
from users.crud import create_user_in_db, get_user_by_email, get_current_user, update_user_in_db
from users.models import User
from users.schema import UserReadSchema, UserCreateSchema, TokenBaseSchema, UserUpdateSchema
from users.security import ACCESS_TOKEN_EXPIRE_MINUTES, create_access_token, verify_password

load_dotenv()


router = APIRouter()


@router.post(
    "/registration",
    response_model=UserReadSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_user(
    user_data: UserCreateSchema,
    db: AsyncSession = Depends(get_db)
):
    if user_data.email != os.environ["ADMIN_EMAIL"]:
        raise HTTPException(
            status_code=400,
            detail="Sorry, you have no permission to registration"
        )
    stmt = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    user_db = stmt.scalar_one_or_none()
    if user_db:
        raise HTTPException(
            status_code=400,
            detail="User with taken email already exist"
        )

    user = await create_user_in_db(
        email=str(user_data.email),
        password=user_data.password,
        db=db
    )

    return user

# TODO create login, update, retrieve endpoints, and endpoint to addition avatar
@router.post("/login", response_model=TokenBaseSchema)
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: AsyncSession = Depends(get_db)
):
    db_user = await get_user_by_email(email=form_data.username, db=db)

    if not db_user or not verify_password(plain_password=form_data.password, hashed_password=db_user.hashes_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserReadSchema)
async def read_me(current_user: UserReadSchema = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserReadSchema, status_code=status.HTTP_200_OK)
async def update_user(
        user_data: UserUpdateSchema,
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    update_data = user_data.model_dump(exclude_unset=True)

    updated_user = await update_user_in_db(
        email=str(current_user.email),
        update_data=update_data,
        db=db
    )

    return updated_user


@router.post("/me/upload_avatar")
async def upload_file(
        file: UploadFile = File(...),
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File is not an image")

    filename = f"user_{current_user.id}.jpg"
    file_path = os.path.join("static", "avatars", filename)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    user = await get_user_by_email(email=str(current_user.email), db=db)
    user.avatar = f"/static/avatars/{filename}"

    await db.commit()
    return {"detail": "Avatar uploaded successfully", "avatar_url": user.avatar}
