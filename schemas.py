
from pydantic import BaseModel, EmailStr, ConfigDict


# AUTHENTICATION SCHEMAS

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


# ONE-TO-ONE SCHEMAS

class ProfileCreate(BaseModel):
    age: int
    phone: str
    city: str


class ProfileResponse(BaseModel):
    id: int
    age: int
    phone: str
    city: str
    user_id: int

    model_config = ConfigDict(from_attributes=True)


# ONE-TO-MANY SCHEMAS

class AddressCreate(BaseModel):
    street: str
    city: str
    pincode: str


class AddressResponse(BaseModel):
    id: int
    street: str
    city: str
    pincode: str
    user_id: int

    model_config = ConfigDict(from_attributes=True)


# MANY-TO-MANY SCHEMAS

class CourseCreate(BaseModel):
    course_name: str
    duration: str


class CourseResponse(BaseModel):
    id: int
    course_name: str
    duration: str

    model_config = ConfigDict(from_attributes=True)


class UserWithCourses(BaseModel):
    id: int
    name: str
    email: EmailStr
    courses: list[CourseResponse]

    model_config = ConfigDict(from_attributes=True)
