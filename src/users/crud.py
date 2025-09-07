from fastapi import HTTPException, Depends, UploadFile
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from users.models import User
from users.schema import UserCreateSchema, UserReadSchema
from users.security import hash_password, decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


async def create_user_in_db(
        email: str,
        password: str,
        db: AsyncSession
):
    hashed_pass = hash_password(password)

    user = User(
        email=email,
        hashes_password=hashed_pass,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


async def get_user_by_email(
        email: str,
        db: AsyncSession
):
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: AsyncSession = Depends(get_db)
) -> UserReadSchema:
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    email = payload.get("sub")
    if email is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    db_user = await get_user_by_email(email=email, db=db)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserReadSchema.model_validate(db_user)


async def update_user_in_db(
        email: str,
        update_data: dict,
        db: AsyncSession
):
    user = await get_user_by_email(email=email, db=db)

    if "first_name" in update_data:
        user.first_name = update_data["first_name"]

    if "last_name" in update_data:
        user.last_name = update_data["last_name"]

    if "info" in update_data:
        user.info = update_data["info"]

    if "birth_date" in update_data:
        user.birth_date = update_data["birth_date"]

    await db.commit()
    await db.refresh(user)
    return user
