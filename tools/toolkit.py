# tools/toolkit.py
# OpenAI-compatible function-calling tools for RPG agents

from typing import TypedDict, Literal
import random
import datetime
from utilities.db_utils import add_item_to_inventory, get_inventory, remove_item_from_inventory, transfer_item_between_agents, log_event

# --- TOOL DEFINITIONS ---

class RollDiceParams(TypedDict):
    sides: int
    number: int

def roll_dice(params: RollDiceParams):
    results = [random.randint(1, params["sides"]) for _ in range(params["number"])]
    return {"result": results, "total": sum(results)}

class GetInventoryParams(TypedDict):
    agent_name: str

def get_inventory_tool(params: GetInventoryParams):
    inventory = get_inventory(params["agent_name"])
    return {"inventory": inventory}

class AddItemParams(TypedDict):
    agent_name: str
    item_name: str
    quantity: int

def add_item_tool(params: AddItemParams):
    add_item_to_inventory(params["agent_name"], params["item_name"], params["quantity"])
    return {"message": f"Added {params['quantity']} x {params['item_name']} to {params['agent_name']}."}

class RemoveItemParams(TypedDict):
    agent_name: str
    item_name: str
    quantity: int

def remove_item_tool(params: RemoveItemParams):
    success = remove_item_from_inventory(params["agent_name"], params["item_name"], params["quantity"])
    if success:
        return {"message": f"Removed {params['quantity']} x {params['item_name']} from {params['agent_name']}."}
    else:
        return {"error": "Failed to remove items (not enough in inventory)."}

class TransferItemParams(TypedDict):
    from_agent: str
    to_agent: str
    item_name: str
    quantity: int

def transfer_item_tool(params: TransferItemParams):
    success = transfer_item_between_agents(params["from_agent"], params["to_agent"], params["item_name"], params["quantity"])
    if success:
        return {"message": f"Transferred {params['quantity']} x {params['item_name']} from {params['from_agent']} to {params['to_agent']}."}
    else:
        return {"error": "Failed to transfer (insufficient inventory)."}

class CombatParams(TypedDict):
    attacker: str
    defender: str
    attack_strength: int
    defense: int


def resolve_combat(params: CombatParams):
    roll = random.randint(1, 20)
    outcome = "hit" if (roll + params["attack_strength"]) > params["defense"] else "miss"
    return {"roll": roll, "outcome": outcome}

class LogEventParams(TypedDict):
    description: str

def log_event_tool(params: LogEventParams):
    timestamp = datetime.datetime.now().isoformat()
    log_event(f"{timestamp}: {params['description']}")
    return {"message": "Event logged."}


# --- FUNCTION METADATA ---

TOOL_FUNCTIONS = [
    {
        "function": roll_dice,
        "metadata": {
            "name": "roll_dice",
            "description": "Roll a number of dice with a specified number of sides",
            "parameters": RollDiceParams
        },
    },
    {
        "function": get_inventory_tool,
        "metadata": {
            "name": "get_inventory",
            "description": "Retrieve the inventory for a specific agent",
            "parameters": GetInventoryParams
        },
    },
    {
        "function": add_item_tool,
        "metadata": {
            "name": "add_item_to_inventory",
            "description": "Add an item to an agent's inventory",
            "parameters": AddItemParams
        },
    },
    {
        "function": remove_item_tool,
        "metadata": {
            "name": "remove_item_from_inventory",
            "description": "Remove an item from an agent's inventory",
            "parameters": RemoveItemParams
        },
    },
    {
        "function": transfer_item_tool,
        "metadata": {
            "name": "transfer_item_between_agents",
            "description": "Transfer items from one agent to another",
            "parameters": TransferItemParams
        },
    },
    {
        "function": resolve_combat,
        "metadata": {
            "name": "resolve_combat",
            "description": "Resolve a basic combat interaction between two agents",
            "parameters": CombatParams
        },
    },
    {
        "function": log_event_tool,
        "metadata": {
            "name": "log_event",
            "description": "Log an in-game event to the global state",
            "parameters": LogEventParams
        },
    },
]