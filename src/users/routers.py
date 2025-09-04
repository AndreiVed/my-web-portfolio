import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from db.database import get_db
from users.crud import create_user_in_db
from users.models import User
from users.schema import UserReadSchema, UserCreateSchema

load_dotenv()

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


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
