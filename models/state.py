# state_models.py
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import uuid4
from enum import Enum
from .inventory import InventoryItem
from .quests import Quest
from .traits import Trait

class AgentStats(BaseModel):
    hp: int = 100
    max_hp: int = 100
    armor: int = 0
    strength: int = 10
    agility: int = 10
    intelligence: int = 10

class AgentState(BaseModel):
    name: str
    description: Optional[str] = None
    location: Optional[str] = "starting_point"
    stats: AgentStats = Field(default_factory=AgentStats)
    inventory: List[InventoryItem] = Field(default_factory=list)
    traits: List[Trait] = Field(default_factory=list)
    quests: List[Quest] = Field(default_factory=list)
    agenda: Optional[str] = None
    gold: int = 0
