from typing import Optional, List

from sqlalchemy import String, Text, Integer, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.database import Base


class User(Base):
    __tablename__ = "users"
#
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashes_password: Mapped[str] = mapped_column("hashed_password", String(255), nullable=False)
    first_name: Mapped[Optional[str]] = mapped_column(String(50))
    last_name: Mapped[Optional[str]] = mapped_column(String(50))
    info: Mapped[Optional[str]] = mapped_column(Text)
    birth_date: Mapped[Optional[Date]] = mapped_column(Date)
    avatar: Mapped[Optional[str]] = mapped_column(String(255))

    contacts: Mapped[List["Contact"]] = relationship("Contact", back_populates="user")
