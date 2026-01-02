# tools/inventory.py
from pydantic import BaseModel, Field
from typing import Optional, Literal
from uuid import UUID, uuid4
from enum import Enum

class Rarity(str, Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"

class BaseItem(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    weight: float = 0.0
    value: int = 0
    rarity: Rarity = Rarity.COMMON

class Weapon(BaseItem):
    damage: int
    weapon_type: Literal["melee", "ranged"] = "melee"
    durability: Optional[int] = 100

class Armor(BaseItem):
    defense: int
    armor_slot: Literal["head", "chest", "legs", "arms"]
    durability: Optional[int] = 100

class Potion(BaseItem):
    effect: Literal["heal", "boost"]
    potency: int
    duration: Optional[int] = None # in rounds or minutes

class InventoryItem(BaseModel):
    item: BaseItem
    quantity: int = 1

class Inventory(BaseModel):
    owner_id: UUID
    items: list[InventoryItem] = []