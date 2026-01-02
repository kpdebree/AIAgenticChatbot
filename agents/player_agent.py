# agents/player_agent.py
from .base_agent import BaseAgent
from utilities.openai_utils import generate_message
from colorama import Fore

class PlayerAgent(BaseAgent):
    """
    Represents a player-controlled character.
    Can respond to prompts interactively or with AI assistance.
    """
    def __init__(self, name, role, traits=None, db_file="world_state.db", color=Fore.CYAN):
        super().__init__(name, role, db_file, color)
        self.traits = traits or {}
        self.inventory = []

    def speak(self, message=None, client=None, assist=False):
        """
        Either respond manually (human input) or with AI assistance.
        """
        if assist and client:
            prompt = f"""
            You are {self.name}, a {self.role}.
            Respond in-character to this situation:
            "{message}"
            Speak as {self.name}, not as the narrator.
            """
            return generate_message(
            client,
            [{"role": "system", "content": prompt}]
        )
        else:
            # Player-controlled input
            return input(f"{self.color}{self.name}{Fore.WHITE}: ")

    def add_item(self, item):
        self.inventory.append(item)

    def has_item(self, item_name):
        return any(item.lower() == item_name.lower() for item in self.inventory)

    def to_system_message(self, global_state, relevant_memories=[]):
        return {
            "role": "system",
            "content": f"""
            You are {self.name}, a {self.role}.
            Traits: {self.traits}.
            Inventory: {', '.join(self.inventory) if self.inventory else 'Empty'}.
            World context: {', '.join(global_state.get_recent_events())}.
            """
        }
