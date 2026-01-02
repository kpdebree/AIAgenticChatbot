import pickle
import sqlite3
import numpy as np
from collections import deque
from colorama import Fore
from openai import OpenAI
from models.inventory import Inventory
from models.characters import Agent
from utilities.intents_loader import load_intents, get_available_intents
from uuid import UUID, uuid4

class BaseAgent(Agent):
    """
    Base class for all agents. Inherits from Pydantic model `Agent`
    while adding runtime logic for memory, color, and intent management.
    """

    model_config = {"extra": "allow"}  # ✅ allows attributes not in Pydantic schema

    def __init__(
        self,
        name: str,
        role: str,
        agent_id: UUID = None,
        db_file: str = "world_state.db",
        color: str = Fore.WHITE,
        intent_categories=["default_intents"],
        **kwargs
    ):
        # ✅ Build schema data BEFORE calling pydantic init
        data = {
            "id": agent_id or uuid4(),
            "name": name,
            "role": role,
            "inventory": kwargs.pop("inventory", None) or Inventory(owner_id=agent_id or uuid4()),
        }

        # ✅ initialize pydantic BaseModel (Agent)
        super().__init__(**data, **kwargs)

        # ✅ runtime-only attributes (not in schema)
        self.db_file = db_file
        self.color = color
        self.short_term_memory = deque(maxlen=20)
        self.long_term_memory = []
        self.intent_categories = intent_categories
        self.intent_config = load_intents()

    # ---------- Agent Logic ----------

    def get_current_intents(self) -> list[str]:
        return get_available_intents(self.intent_categories, self.intent_config)

    def add_memory(self, memory, embedding=None):
        self.short_term_memory.append(memory)
        if embedding:
            self.long_term_memory.append({"memory": memory, "embedding": embedding})

    def save_memory_to_db(self, memory, embedding=None):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        embedding_blob = pickle.dumps(embedding) if embedding else None
        cursor.execute(
            "INSERT INTO memories (agent_name, memory, embedding) VALUES (?, ?, ?)",
            (self.name, memory["content"], embedding_blob)
        )
        conn.commit()
        conn.close()

    def load_memories_from_db(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT memory, embedding FROM memories WHERE agent_name = ?", (self.name,))
        for memory, embedding_blob in cursor.fetchall():
            embedding = pickle.loads(embedding_blob) if embedding_blob else None
            self.long_term_memory.append({"memory": memory, "embedding": embedding})
        conn.close()

    def _cosine_similarity(self, vec1, vec2):
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

    def to_system_message(self, global_state, relevant_memories=[]):
        raise NotImplementedError("Subclasses must implement `to_system_message`")
