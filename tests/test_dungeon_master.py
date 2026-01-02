# test_dungeon_master.py
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.dm_agent import DungeonMaster
from models.scene import Scene
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# Mock OpenAI LLM (stubbed for now)
def mock_generate_message(client, prompt, max_tokens=800):
    print("\n--- LLM PROMPT ---")
    print(prompt.strip())
    return "🧙 The wind howls over the Silverlight Hills, where shadows stir and secrets await..."

# Monkeypatch the generate_message function
import utilities.openai_utils
utilities.openai_utils.generate_message = mock_generate_message

# Dummy global state with stubbed methods
class DummyGlobalState:
    def get_recent_events(self):
        return ["The moon turned red", "Bandits raided a caravan"]

    def add_event(self, event):
        print(f"[Global Event Added] {event}")
        return event

    @property
    def shared_knowledge(self):
        return ["A dragon sleeps beneath the hills"]

# Instantiate

load_dotenv()
client = OpenAI(api_key=os.getenv("API_KEY"))
global_state = DummyGlobalState()
dm = DungeonMaster(client=client, global_state=global_state)

# Create test scene
scene = dm.set_scene("Silverlight Tavern", "Investigate the barkeep’s death")

# Run intro
intro = dm.narrate_scene_intro(scene)
print("\n--- SCENE INTRO ---")
print(intro)
