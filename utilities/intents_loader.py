import yaml

def load_intents(filepath="data/intentions/intentions.yaml") -> dict:
    with open(filepath, "r") as f:
        return yaml.safe_load(f)

def get_available_intents(categories: list[str], intent_data: dict) -> list[str]:
    intents = []
    for cat in categories:
        intents.extend(intent_data.get(cat, []))
    return sorted(set(intents))