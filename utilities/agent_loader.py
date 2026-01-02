# utilities/agent_loader.py

import os
import json
import sqlite3
from agents.ai_agent import AIAgent
from utilities.colors import get_fore_color

def load_agents_from_json(data_folder: str, db_file: str, client):
    """
    Load agents from JSON and insert into DB if not present.
    """
    agents = []
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    for filename in os.listdir(data_folder):
        if not filename.endswith(".json"):
            continue

        filepath = os.path.join(data_folder, filename)
        with open(filepath, "r") as file:
            agent_data = json.load(file)

        # Check for existing agent in DB
        cursor.execute("SELECT id FROM agents WHERE name = ?", (agent_data["name"],))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO agents (name, role, personality, goals, ethics, color)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                agent_data["name"],
                agent_data["role"],
                agent_data["personality"],
                ", ".join(agent_data["goals"]),
                agent_data["ethics"],
                agent_data["color"]
            ))
            conn.commit()

        agent = AIAgent(
            name=agent_data["name"],
            role=agent_data["role"],
            personality=agent_data["personality"],
            goals=agent_data["goals"],
            ethics=agent_data["ethics"],
            db_file=db_file,
            color=get_fore_color(agent_data.get("color", "WHITE")),
            client=client
        )
        agents.append(agent)

    conn.close()
    return agents
