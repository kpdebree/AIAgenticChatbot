# systems/scene_manager.py

from colorama import Fore, Style
from models.scene import Scene
from typing import List
import time

class SceneManager:
    def __init__(self, dungeon_master, agents: List, global_state):
        self.dungeon_master = dungeon_master
        self.agents = agents
        self.global_state = global_state

    def play_scene(self, scene: Scene):
        """Run a turn-based scene moderated by the Dungeon Master."""
        print(f"{Fore.MAGENTA}--- SCENE START: {scene.location_name} ---{Style.RESET_ALL}")
        print(self.dungeon_master.narrate_scene_intro(scene))
        time.sleep(1)

        while not self.dungeon_master.check_scene_end(scene):
            next_agent = self.dungeon_master.enforce_turn_order(self.agents)
            user_prompt = f"What will {next_agent.name} do or say next?"
            print(f"{next_agent.color}{next_agent.name}{Style.RESET_ALL}: ", end="")
            response = input()

            narration = self.dungeon_master.narrate_transition(response)
            print(f"{Fore.MAGENTA}DM Narration:{Style.RESET_ALL} {narration}")

            self.global_state.add_event(f"{next_agent.name} acted: {response}")
            scene.round += 1

        # Conclude the scene
        scene.is_concluded = True
        scene.ended_at = scene.ended_at or scene.started_at  # Or datetime.utcnow()
        conclusion = self.dungeon_master.conclude_scene(scene)
        print(f"\n{Fore.MAGENTA}--- SCENE CONCLUDES ---{Style.RESET_ALL}")
        print(conclusion)
