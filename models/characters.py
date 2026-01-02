from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from uuid import UUID, uuid4
from models.inventory import Inventory
from models.locations import LocationID
from enum import Enum

class PersonalityTrait(str, Enum):
    GREEDY = "greedy"
    HONORABLE = "honorable"
    COWARDLY = "cowardly"
    BRAVE = "brave"
    CURIOUS = "curious"
    CRUEL = "cruel"
    KIND = "kind"

class Stats(BaseModel):
    strength: int = 5
    agility: int = 5
    intelligence: int = 5
    armor: int = 0
    hp: int = 100

class BaseCharacter(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    is_alive: bool = True
    location_id: Optional[LocationID] = None

class Agent(BaseCharacter):
    is_hostile: bool = False
    stats: Stats = Field(default_factory=Stats)
    traits: List[PersonalityTrait] = []
    inventory: Optional[Inventory] = None

class NPC(BaseCharacter):
    is_recruitable: bool = False
    role: Optional[str] = None

class Villain(Agent):
    is_hostile: bool = True
    objective: Optional[str] = None