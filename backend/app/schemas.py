from typing import Literal
from pydantic import BaseModel, EmailStr, Field, AwareDatetime

class Register(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: Literal["student", "tutor"]
class NameIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
class SubjectIn(BaseModel):
    code: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=2, max_length=80)
class Profile(BaseModel):
    bio: str = Field("", max_length=500)
    semester: int = Field(ge=1, le=8)
    subject_ids: list[int]
class SlotIn(BaseModel):
    start_time: AwareDatetime
    end_time: AwareDatetime
class BookIn(BaseModel):
    slot_id: int
    subject_id: int
class Status(BaseModel):
    status: Literal["confirmed", "completed", "cancelled"]
class ReviewIn(BaseModel):
    booking_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field("", max_length=500)
