from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# --- User ---

class UserCreate(BaseModel):
    name: str
    email: str
    role: str
    password: str


class UserShort(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    model_config = {"from_attributes": True}


# --- Tour ---

class TourCreate(BaseModel):
    title: str
    country: str
    price: int
    max_people: int


class TourUpdate(BaseModel):
    title: str = None
    country: str = None
    price: int = None
    max_people: int = None


class TourShort(BaseModel):
    id: int
    title: str
    price: int

    model_config = {"from_attributes": True}


class TourResponse(BaseModel):
    id: int
    title: str
    country: str
    price: int
    max_people: int
    organizer_id: int
    description: Optional[str]

    model_config = {"from_attributes": True}


# --- Booking ---

class BookingCreate(BaseModel):
    tour_id: int


class BookingResponse(BaseModel):
    id: int
    status: str
    tour: TourShort
    user: UserShort

    model_config = {"from_attributes": True}
    
    
class BookingStatusUpdate(BaseModel):
    status: str
    
    
class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    
    
# --- Post ---

class PostCreate(BaseModel):
    text: str


class PostResponse(BaseModel):
    id: int
    text: str
    created_at: datetime
    author: UserShort

    model_config = {"from_attributes": True}