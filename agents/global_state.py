class GlobalState:
    def __init__(self):
        self.shared_knowledge = []
        self.time = 0  # Optional: track time in turns or scenes
        self.current_location = None  # Optional: tie agents to places

    def add_event(self, event):
        """Add a new event to the global state."""
        self.shared_knowledge.append(event)
        print(f"[Global Event]: {event}")

    def get_recent_events(self, count=5):
        """Retrieve the most recent events."""
        return self.shared_knowledge[-count:]

    def display(self):
        """Display all global state events."""
        print("\nGlobal State:")
        for event in self.shared_knowledge:
            print(f" - {event}")
