# models/scene.py

from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from typing import List, Optional
from datetime import datetime, timezone

class Scene(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    location_name: str
    participant_ids: List[UUID]
    objective: str
    round: int = 0
    max_rounds: int = 8
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ended_at: Optional[datetime] = None
    is_concluded: bool = False
