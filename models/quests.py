
# models/quests.py
from __future__ import annotations
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict
from uuid import UUID, uuid4
from enum import Enum
from datetime import datetime, timedelta, timezone


class QuestStatus(str, Enum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    COMPLETE = "complete"
    FAILED = "failed"


class QuestVisibility(str, Enum):
    PUBLIC = "public"
    SECRET = "secret"
    HIDDEN = "hidden"  # even players may not see this initially


class QuestTask(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    description: str
    required_items: List[str] = Field(default_factory=list)  # names/ids
    target_location_id: Optional[UUID] = None
    completed: bool = False


class QuestReward(BaseModel):
    gold: int = 0
    items: Dict[str, int] = Field(default_factory=dict)  # item_name -> quantity
    reputation_delta: Dict[str, int] = Field(default_factory=dict)  # faction_id -> +/-


class Quest(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    blurb: Optional[str] = None
    giver_npc_id: Optional[UUID] = None
    faction_id: Optional[UUID] = None
    region_id: Optional[UUID] = None
    start_location_id: Optional[UUID] = None

    visibility: QuestVisibility = QuestVisibility.PUBLIC
    status: QuestStatus = QuestStatus.INACTIVE

    tasks: List[QuestTask] = Field(default_factory=list)
    reward: QuestReward = Field(default_factory=QuestReward)

    assigned_agent_ids: List[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    deadline: Optional[datetime] = None  # optional time limit

    @field_validator("deadline")
    def deadline_in_future(cls, v):
        if v and v <= datetime.now(timezone.utc)():
            raise ValueError("deadline must be in the future")
        return v

    def activate(self):
        if self.status in (QuestStatus.COMPLETE, QuestStatus.FAILED):
            return
        self.status = QuestStatus.ACTIVE

    def complete_task(self, task_id: UUID):
        for t in self.tasks:
            if t.id == task_id:
                t.completed = True
                break

    def all_tasks_completed(self) -> bool:
        return all(t.completed for t in self.tasks) if self.tasks else False

    def is_overdue(self) -> bool:
        return bool(self.deadline and datetime.now(timezone.utc)() > self.deadline)

    def evaluate_status(self):
        if self.status not in (QuestStatus.ACTIVE, QuestStatus.INACTIVE):
            return
        if self.is_overdue():
            self.status = QuestStatus.FAILED
        elif self.all_tasks_completed():
            self.status = QuestStatus.COMPLETE
