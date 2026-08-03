import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RoomCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    admin_display_name: str = Field(min_length=1, max_length=80)
    admin_pin: str = Field(min_length=4, max_length=20, pattern=r"^[0-9]+$")


class RoomJoin(BaseModel):
    display_name: str = Field(min_length=1, max_length=80)


class AdminLogin(BaseModel):
    admin_pin: str = Field(min_length=4, max_length=20)


class MembershipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    display_name: str
    room_id: uuid.UUID
    created_at: datetime


class RoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    invite_code: str
    created_at: datetime


class RoomWithTokenOut(BaseModel):
    room: RoomOut
    membership: MembershipOut
    player_token: str
    admin_token: str


class JoinRoomOut(BaseModel):
    room: RoomOut
    membership: MembershipOut
    player_token: str


class AdminTokenOut(BaseModel):
    admin_token: str


class RoomSummaryOut(BaseModel):
    room: RoomOut
    my_membership: MembershipOut
