
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db

from models import (
    User,
    UserProfile,
    Address,
    Course
)

from schemas import (
    ProfileCreate,
    ProfileResponse,
    AddressCreate,
    AddressResponse,
    CourseCreate,
    CourseResponse,
    UserWithCourses
)


router = APIRouter(
    prefix="/relationships",
    tags=["Database Relationships"]
)


# ==================================
# ONE-TO-ONE
# USER AND PROFILE
# ==================================

@router.post(
    "/users/{user_id}/profile",
    response_model=ProfileResponse
)
def create_profile(
    user_id: int,
    profile_data: ProfileCreate,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.profile:
        raise HTTPException(
            status_code=400,
            detail="Profile already exists"
        )

    profile = UserProfile(
        age=profile_data.age,
        phone=profile_data.phone,
        city=profile_data.city,
        user_id=user_id
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return profile


@router.get(
    "/users/{user_id}/profile",
    response_model=ProfileResponse
)
def get_profile(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not user.profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    return user.profile


# ==================================
# ONE-TO-MANY
# USER AND ADDRESSES
# ==================================

@router.post(
    "/users/{user_id}/addresses",
    response_model=AddressResponse
)
def create_address(
    user_id: int,
    address_data: AddressCreate,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    address = Address(
        street=address_data.street,
        city=address_data.city,
        pincode=address_data.pincode,
        user_id=user_id
    )

    db.add(address)
    db.commit()
    db.refresh(address)

    return address


@router.get(
    "/users/{user_id}/addresses",
    response_model=list[AddressResponse]
)
def get_addresses(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user.addresses


# ==================================
# MANY-TO-MANY
# USERS AND COURSES
# ==================================

@router.post(
    "/courses",
    response_model=CourseResponse
)
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db)
):

    course = Course(
        course_name=course_data.course_name,
        duration=course_data.duration
    )

    db.add(course)
    db.commit()
    db.refresh(course)

    return course


@router.post(
    "/users/{user_id}/courses/{course_id}"
)
def assign_course(
    user_id: int,
    course_id: int,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    if course in user.courses:
        raise HTTPException(
            status_code=400,
            detail="Course already assigned"
        )

    user.courses.append(course)

    db.commit()

    return {
        "message": "Course assigned successfully",
        "user_id": user_id,
        "course_id": course_id
    }


@router.get(
    "/users/{user_id}/courses",
    response_model=UserWithCourses
)
def get_user_courses(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user
