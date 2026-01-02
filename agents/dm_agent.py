# agents/dungeon_master.py
from colorama import Fore, Style
from utilities.openai_utils import generate_message
import random
from models.scene import Scene
from models.characters import Agent
from models.locations import Location
from models.quests import Quest
from models.inventory import Inventory
from datetime import datetime, timezone
from openai import OpenAI

class DungeonMaster:
    def __init__(self, client: OpenAI, global_state, db_file="world_state.db"):
        self.client = client
        self.global_state = global_state
        self.db_file = db_file
        self.name = "Dungeon Master"
        self.color = Fore.MAGENTA
        self.max_rounds = 8
        self.scene_summary = ""
        self.current_round = 0
        self.max_tokens = 800

    def narrate_scene_intro(self, scene: Scene):
        """Generate an introductory narration for a scene."""
        intro_prompt = f"""
        You are the Dungeon Master in a fantasy RPG. 
        Describe the scene in vivid, third-person language.
        The setting is {scene.location_name} and the objective is {scene.objective}.
        The current world events are: {', '.join(self.global_state.get_recent_events())}.
        """
        return generate_message(
            self.client,
            [{"role": "system", "content": intro_prompt}],
            max_tokens=self.max_tokens
        )

    def narrate_transition(self, previous_action):
        """Summarize the consequences of an action or dialogue."""
        transition_prompt = f"""
        Summarize what just happened in a neutral, third-person narration.
        Describe environmental reactions, mood, and next possible directions.
        Input action: "{previous_action}"
        """
        return generate_message(
        self.client,
        [{"role": "system", "content": transition_prompt}],
        max_tokens=self.max_tokens
    )

    def describe_location(self, location: Location, region_name: str = "", faction_name: str = ""):
        """Generate a rich description of a location."""
        prompt = f"""
        You are the Dungeon Master. Describe the following location:
        Name: {location.name}
        Description: {location.description}
        Type: {location.location_type}
        Faction Owner: {faction_name or location.faction_id}
        Region: {region_name or location.region_id}
        """
        return generate_message(
        self.client,
        [{"role": "system", "content": prompt}],
        max_tokens=self.max_tokens
    )
    

    def display_inventory(self, agent: Agent):
        """Summarize what an agent is currently carrying."""
        if not agent.inventory or not agent.inventory.items:
            return f"{agent.name} is not carrying anything."
        summary = f"{agent.name}'s Inventory:\n"
        for item in agent.inventory.items:
            summary += f" - {item.name}: {item.description} (x{item.quantity})\n"
        return summary.strip()

    def start_quest(self, quest: Quest):
        """Narrate the beginning of a quest."""
        prompt = f"""
        Narrate the beginning of this quest:
        Title: {quest.title}
        Description: {quest.description}
        Location: {quest.location_id}
        Rewards: {', '.join([reward.name for reward in quest.rewards])}
        """
        return generate_message(
        self.client,
        [{"role": "system", "content": prompt}]
    )

    def check_quest_status(self, quest: Quest):
        """Return a narration based on whether a quest is completed or not."""
        if quest.is_completed:
            return f"The quest '{quest.title}' has been completed."
        return f"The quest '{quest.title}' is still in progress."

    def reveal_agenda(self, agent: Agent):
        """Reveal an agent's hidden agenda, if any."""
        if agent.agenda:
            return f"You sense that {agent.name} has an underlying goal: {agent.agenda}"
        return f"{agent.name} seems straightforward—for now."

    def moderate_conversation(self, speaker_name, dialogue):
        """Wrap a character's speech in narration context."""
        return f"{speaker_name} says, \"{dialogue}\""

    def announce_event(self, event: str):
        """Add and announce a new global event."""
        self.global_state.add_event(event)
        return f"A new event has occurred: {event}"

    def enforce_turn_order(self, agents: list[Agent]) -> Agent:
        """Decide who speaks next."""
        return random.choice(agents)

    def check_scene_end(self, scene: Scene):
        """End condition for a scene."""
        if scene.round >= scene.max_rounds:
            return True
        if any("dragon defeated" in e.lower() for e in self.global_state.shared_knowledge):
            return True
        return False

    def conclude_scene(self, scene: Scene):
        """Summarize the scene before ending."""
        summary_prompt = f"""
        As Dungeon Master, summarize how the scene concluded.
        Objective: {scene.objective}
        Recent events: {', '.join(self.global_state.get_recent_events())}.
        """
        return generate_message(
        self.client,
        [{"role": "system", "content": summary_prompt}],
        max_tokens=self.max_tokens
    )

    def set_scene(self, location_name: str, objective: str) -> Scene:
        return Scene(
            location_name=location_name,
            objective=objective,
            participant_ids=[],  # 👈 Add this line (or pass real UUIDs)
            current_round=0,
            max_rounds=8
        )
