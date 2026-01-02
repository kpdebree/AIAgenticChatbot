from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID, uuid4
from enum import Enum

class LocationID(str, Enum):
    TAVERN = "tavern"
    FOREST = "forest"
    CASTLE = "castle"
    ROAD = "road"

# --- REGION MODEL ---
class Region(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    climate: Optional[str] = None
    controlling_faction: Optional[str] = None

# --- LOCATION MODEL ---
class Location(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    region_id: UUID
    owner_id: Optional[UUID] = None # May be a faction, character, or None
    type: Optional[str] = Field(default=None, description="e.g. tavern, house, church")

# --- FACTION MODEL ---
class Faction(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    leader_id: Optional[UUID] = None
    ideology: Optional[str] = None
    territory_ids: List[UUID] = []