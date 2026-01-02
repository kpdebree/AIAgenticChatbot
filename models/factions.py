from typing import List, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field


# --- REFACTORED FACTION MODEL ---
class Faction(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    leader_id: Optional[UUID] = None # Reference to character
    ideology: Optional[str] = None # Could later be a subclass or Enum
    member_ids: List[UUID] = [] # List of character or agent IDs
    controlled_location_ids: List[UUID] = [] # Directly controlled locations
    region_ids: List[UUID] = [] # Broad influence/claims over regions
    is_hostile: bool = False # Useful for AI conflict resolution