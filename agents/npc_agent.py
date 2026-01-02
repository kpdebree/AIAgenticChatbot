# agents/npc_agent.py
from .base_agent import BaseAgent
from colorama import Fore

class NPCAgent(BaseAgent):
    """
    Lightweight NPC for static or scripted responses.
    Useful for barkeeps, priests, merchants, etc.
    """
    def __init__(self, name, role, behavior=None, db_file="world_state.db", color=Fore.YELLOW):
        super().__init__(name, role, db_file, color)
        self.behavior = behavior or {}

    def respond(self, topic):
        """Return a fixed or context-sensitive line."""
        if topic in self.behavior:
            return f"{self.name} ({self.role}): {self.behavior[topic]}"
        return f"{self.name} ({self.role}) shrugs. 'I don't know anything about that.'"

    def to_system_message(self, global_state, relevant_memories=[]):
        return {
            "role": "system",
            "content": f"""
            You are {self.name}, a {self.role}.
            Behaviors: {', '.join(self.behavior.keys())}.
            World events: {', '.join(global_state.get_recent_events())}.
            """
        }
