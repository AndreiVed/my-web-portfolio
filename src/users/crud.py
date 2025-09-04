from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from users.models import User
from users.schema import UserCreateSchema
from users.security import hash_password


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
