import uuid

from pydantic import BaseModel


class ScoreboardEntry(BaseModel):
    id: uuid.UUID
    name: str
    points: int
