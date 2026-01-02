# models/world_state.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone
from enum import Enum

# Import your other models
# Adjust import paths to match your project layout
from models.locations import Region, Location
from models.quests import Quest, QuestStatus
from models.factions import Faction  # if you placed Faction there
# If your characters/agents models are elsewhere, import them:
# from models.characters import Agent, NPC

class SceneState(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    location_id: UUID
    objective: str
    active_agent_ids: List[UUID] = Field(default_factory=list)
    round_i: int = 0
    max_rounds: int = 8
    started_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    concluded_at: Optional[datetime] = None
    summary: Optional[str] = None
    active: bool = True

    def next_round(self):
        if not self.active:
            return
        self.round_i += 1
        if self.round_i >= self.max_rounds:
            self.end("Turn limit reached.")

    def end(self, summary: Optional[str] = None):
        self.active = False
        self.concluded_at = datetime.now(timezone.utc)()
        self.summary = summary or self.summary

class TimeScale(str, Enum):
    TURNS = "turns"
    MINUTES = "minutes"
    HOURS = "hours"
    DAYS = "days"

class WorldState(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    current_time: datetime = Field(default_factory=datetime.now(timezone.utc))
    time_scale: TimeScale = TimeScale.TURNS

    # Registries — these are your world indexes
    regions: Dict[UUID, Region] = Field(default_factory=dict)
    locations: Dict[UUID, Location] = Field(default_factory=dict)
    factions: Dict[UUID, Faction] = Field(default_factory=dict)

    # If you’re storing characters/agents/NPCs in a Pydantic model, add registries here
    agents: Dict[UUID, dict] = Field(default_factory=dict)  # or Agent
    npcs: Dict[UUID, dict] = Field(default_factory=dict)    # or NPC

    quests: Dict[UUID, Quest] = Field(default_factory=dict)
    scenes: Dict[UUID, SceneState] = Field(default_factory=dict)

    # World log (simple)
    events_log: List[str] = Field(default_factory=list)

    # ------------- Time & Events -------------
    def log(self, message: str):
        ts = datetime.now(timezone.utc)().isoformat(timespec="seconds")
        self.events_log.append(f"[{ts}] {message}")

    def advance_time(self, amount: int = 1, unit: Optional[TimeScale] = None):
        unit = unit or self.time_scale
        if unit == TimeScale.TURNS:
            # abstract turns; keep current_time for logging
            pass
        elif unit == TimeScale.MINUTES:
            self.current_time += timedelta(minutes=amount)
        elif unit == TimeScale.HOURS:
            self.current_time += timedelta(hours=amount)
        elif unit == TimeScale.DAYS:
            self.current_time += timedelta(days=amount)

    # ------------- Regions & Locations -------------
    def add_region(self, region: Region):
        self.regions[region.id] = region
        self.log(f"Region added: {region.name}")

    def add_location(self, location: Location):
        self.locations[location.id] = location
        self.log(f"Location added: {location.name}")

    def move_character(self, character_id: UUID, to_location_id: UUID, is_agent: bool = True):
        registry = self.agents if is_agent else self.npcs
        char = registry.get(character_id)
        if not char:
            return
        old = char.get("location_id")
        char["location_id"] = to_location_id
        self.log(f"{char.get('name','?')} moved from {old} to {to_location_id}")

        # Optional: update location presence lists if you track them

    # ------------- Factions -------------
    def add_faction(self, faction: Faction):
        self.factions[faction.id] = faction
        self.log(f"Faction added: {faction.name}")

    def set_location_owner(self, location_id: UUID, owner_faction_id: Optional[UUID]):
        loc = self.locations.get(location_id)
        if not loc:
            return
        loc.owner_id = owner_faction_id
        self.log(f"Ownership updated for {loc.name}: {owner_faction_id}")

    # ------------- Quests -------------
    def add_quest(self, quest: Quest):
        self.quests[quest.id] = quest
        self.log(f"Quest added: {quest.name}")

    def assign_quest(self, quest_id: UUID, agent_ids: List[UUID]):
        q = self.quests.get(quest_id)
        if not q:
            return
        for a in agent_ids:
            if a not in q.assigned_agent_ids:
                q.assigned_agent_ids.append(a)
        q.activate()
        self.log(f"Quest assigned: {q.name} -> {len(agent_ids)} agent(s)")

    def update_quest_status(self, quest_id: UUID):
        q = self.quests.get(quest_id)
        if not q:
            return
        before = q.status
        q.evaluate_status()
        after = q.status
        if before != after:
            self.log(f"Quest status changed: {q.name} {before} → {after}")

    # ------------- Scenes -------------
    def create_scene(self, name: str, location_id: UUID, objective: str,
                     active_agent_ids: Optional[List[UUID]] = None,
                     max_rounds: int = 8) -> SceneState:
        scene = SceneState(
            name=name,
            location_id=location_id,
            objective=objective,
            active_agent_ids=active_agent_ids or [],
            max_rounds=max_rounds,
        )
        self.scenes[scene.id] = scene
        self.log(f"Scene created: {scene.name} at {location_id}")
        return scene

    def end_scene(self, scene_id: UUID, summary: Optional[str] = None):
        scene = self.scenes.get(scene_id)
        if not scene:
            return
        scene.end(summary)
        self.log(f"Scene ended: {scene.name}. Summary: {scene.summary or '—'}")

    # ------------- Convenience Lookups -------------
    def get_recent_events(self, count: int = 5) -> List[str]:
        return self.events_log[-count:]
