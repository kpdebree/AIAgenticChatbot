# state_models.py
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import uuid4
from enum import Enum

class TraitType(str, Enum):
    VIRTUE = "virtue"
    VICE = "vice"
    PERSONALITY = "personality"

class Trait(BaseModel):
    name: str
    description: Optional[str] = None
    type: TraitType