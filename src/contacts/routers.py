from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from contacts.models import Contact
from contacts.schema import ContactReadSchema, ContactCreateSchema, ContactUpdateSchema
from db.database import get_db
from users.crud import get_current_user
from users.models import User
from users.schema import UserReadSchema

router = APIRouter()


@router.get("/contacts",
            response_model=list[ContactReadSchema],
            status_code=status.HTTP_200_OK
            )
async def get_contacts(
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=403, detail="Not authorization")

    stmt = await db.execute(select(Contact))
    contacts = stmt.scalars().all()
    return contacts


@router.get("/contacts/{id}",
            response_model=ContactReadSchema,
            status_code=status.HTTP_200_OK
            )
async def get_contacts(
        id: int,
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=403, detail="Not authorization!")

    stmt = await db.execute(select(Contact).where(Contact.id == id))
    contact = stmt.scalar_one_or_none()
    if not contact:
        raise HTTPException(status_code=404, detail="This contact is not found.")

    return contact


@router.patch("/contacts/{id}",
            response_model=ContactReadSchema,
            status_code=status.HTTP_200_OK
            )
async def get_contacts(
        id: int,
        data: ContactUpdateSchema,
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=403, detail="Not authorization!")

    stmt = await db.execute(select(Contact).where(Contact.id == id))
    contact = stmt.scalar_one_or_none()
    if not contact:
        raise HTTPException(status_code=404, detail="This contact is not found.")

    update_data = data.model_dump(exclude_unset=True)
    if "type" in update_data:
        contact.type = update_data["type"]

    if "value" in update_data:
        contact.value = update_data["value"]

    await db.commit()
    await db.refresh(contact)

    return contact


@router.post("/contacts",
             response_model=ContactReadSchema,
             status_code=status.HTTP_201_CREATED
             )
async def create_contact(
        data: ContactCreateSchema,
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=403, detail="Not authorization")

    stmt = await db.execute(
        select(Contact).where(Contact.type == data.type)
    )
    contact = stmt.scalar_one_or_none()
    if contact:
        raise HTTPException(
            status_code=400,
            detail="This contact already exist"
        )

    stmt = await db.execute(select(User).where(User.id == current_user.id))
    user = stmt.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=400,
            detail="User with this ID not found."
        )

    contact = Contact(
        type=data.type,
        value=data.value,
        user=user
    )

    db.add(contact)
    await db.commit()
    await db.refresh(contact)

    return contact

@router.delete(
    "/contacts/{id}",
    status_code=200
)
async def delete_contact(
        id: int,
        db: AsyncSession = Depends(get_db),
        current_user: UserReadSchema = Depends(get_current_user)
):
    if not current_user:
        raise HTTPException(status_code=403, detail="Not authorization")

    stmt = await db.execute(select(Contact).where(Contact.id == id))
    contact = stmt.scalar_one_or_none()
    if not contact:
        raise HTTPException(status_code=404, detail="This contact is not found.")

    await db.delete(contact)
    await db.commit()

    return "Contact deleted successfully"
