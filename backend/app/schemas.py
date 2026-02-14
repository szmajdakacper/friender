from datetime import datetime
from pydantic import BaseModel, EmailStr


# --- Auth ---
class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Interest ---
class InterestOut(BaseModel):
    id: int
    name: str
    category: str

    model_config = {"from_attributes": True}


class InterestIds(BaseModel):
    interest_ids: list[int]


# --- User ---
class UserOut(BaseModel):
    id: int
    email: str
    username: str
    bio: str | None = ""
    age: int | None = None
    avatar_url: str | None = ""
    created_at: datetime
    interests: list[InterestOut] = []

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    bio: str | None = None
    age: int | None = None
    avatar_url: str | None = None


# --- Swipe ---
class SwipeCreate(BaseModel):
    user_id: int
    is_right: bool


class SwipeOut(BaseModel):
    id: int
    swiped_id: int
    is_right: bool
    is_match: bool = False

    model_config = {"from_attributes": True}


# --- Match ---
class MatchUserOut(BaseModel):
    id: int
    username: str
    bio: str | None = ""
    age: int | None = None
    avatar_url: str | None = ""
    interests: list[InterestOut] = []

    model_config = {"from_attributes": True}


class MatchOut(BaseModel):
    id: int
    user: MatchUserOut
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Message ---
class MessageCreate(BaseModel):
    content: str


class MessageOut(BaseModel):
    id: int
    match_id: int
    sender_id: int
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Discover ---
class DiscoverUserOut(BaseModel):
    id: int
    username: str
    bio: str | None = ""
    age: int | None = None
    avatar_url: str | None = ""
    interests: list[InterestOut] = []
    common_interests_count: int = 0

    model_config = {"from_attributes": True}
