# main.py

import os
from openai import OpenAI
from dotenv import load_dotenv

from utilities.agent_loader import load_agents_from_json
from utilities.setup_db import setup_database
from utilities.colors import get_fore_color
from agents.global_state import GlobalState
from agents.interactions import multi_agent_interaction

load_dotenv()

DB_FILE = "world_state.db"
AGENT_FOLDER = "data/agents/"

def main():
    # Setup
    api_key = os.getenv("API_KEY")
    if not api_key:
        raise ValueError("API_KEY not found in environment variables.")
    client = OpenAI(api_key=api_key)

    setup_database(DB_FILE)

    # Load agents
    agents = load_agents_from_json(AGENT_FOLDER, DB_FILE, client)
    print("Loaded Agents:")
    for agent in agents:
        print(f"- {agent.name} ({agent.role})")

    # Initialize Global State
    global_state = GlobalState()
    global_state.add_event("A dragon has been spotted near the Old Oak Tree.")

    # Conversation
    topic = "What should we do about the dragon near the village?"
    print("\nStarting Multi-Agent Conversation...")
    if len(agents) > 1:
        conversation_log = multi_agent_interaction(agents, topic, global_state, client)
        print("\nConversation Log:")
        for name, message in conversation_log:
            print(f"{name}: {message}")
    else:
        print("Not enough agents to start a conversation.")

if __name__ == "__main__":
    main()
