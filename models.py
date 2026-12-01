
from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    ForeignKey,
    DateTime,
    Integer,
    Column,
    Table,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


# MANY-TO-MANY ASSOCIATION TABLE

student_courses = Table(
    "student_courses",
    Base.metadata,

    Column(
        "user_id",
        Integer,
        ForeignKey("users.id"),
        primary_key=True
    ),

    Column(
        "course_id",
        Integer,
        ForeignKey("courses.id"),
        primary_key=True
    )
)


# USER MODEL

class User(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100)
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255)
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    # ONE-TO-ONE

    profile: Mapped["UserProfile"] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # ONE-TO-MANY

    addresses: Mapped[list["Address"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    # MANY-TO-MANY

    courses: Mapped[list["Course"]] = relationship(
        secondary=student_courses,
        back_populates="users"
    )


# REFRESH TOKEN MODEL

class RefreshToken(Base):

    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True
    )

    token_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        index=True
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# ONE-TO-ONE MODEL

class UserProfile(Base):

    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    age: Mapped[int] = mapped_column(Integer)

    phone: Mapped[str] = mapped_column(String(15))

    city: Mapped[str] = mapped_column(String(100))

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        unique=True
    )

    user: Mapped["User"] = relationship(
        back_populates="profile"
    )


# ONE-TO-MANY MODEL

class Address(Base):

    __tablename__ = "addresses"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    street: Mapped[str] = mapped_column(
        String(255)
    )

    city: Mapped[str] = mapped_column(
        String(100)
    )

    pincode: Mapped[str] = mapped_column(
        String(10)
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    user: Mapped["User"] = relationship(
        back_populates="addresses"
    )


# MANY-TO-MANY MODEL

class Course(Base):

    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    course_name: Mapped[str] = mapped_column(
        String(100)
    )

    duration: Mapped[str] = mapped_column(
        String(50)
    )

    users: Mapped[list["User"]] = relationship(
        secondary=student_courses,
        back_populates="courses"
    )
