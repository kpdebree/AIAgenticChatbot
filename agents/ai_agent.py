from .base_agent import BaseAgent
from utilities.openai_utils import generate_embedding, generate_message

class AIAgent(BaseAgent):
    def __init__(
        self,
        name,
        role,
        personality,
        goals,
        ethics,
        db_file="world_state.db",
        color=None,
        intent_categories=["default_intents"],
        client=None
    ):
        super().__init__(
            name=name,
            role=role,
            db_file=db_file,
            color=color,
            intent_categories=intent_categories
        )
        self.personality = personality
        self.goals = goals
        self.ethics = ethics
        self.client = client

    def retrieve_relevant_memories(self, query_text, global_state):
        query_embedding = generate_embedding(self.client, query_text)
        relevant_memories = self.query_memories(query_embedding)
        shared_knowledge = global_state.get_recent_events()
        return relevant_memories + shared_knowledge

    def respond_to(self, last_message, global_state):
        relevant_memories = self.retrieve_relevant_memories(last_message, global_state)

        prompt = f"""
        You are {self.name}, a {self.role} in a fantasy world.
        Personality: {self.personality}.
        Goals: {', '.join(self.goals)}.
        Ethics: {self.ethics}.

        Your memory includes:
        {chr(10).join(relevant_memories) if relevant_memories else 'No relevant memory.'}

        The world events are:
        {chr(10).join(global_state.get_recent_events())}.

        The last message in the scene was:
        "{last_message}"

        In character, respond with speech, action, or internal thought.
        Your response must be in JSON with the following keys:
            - response_text: the natural language reply.
            - intent: the purpose of your message (e.g. Inform, Inquire, Reflect).
            - stop_token: one of [[CONTINUE]], [[PASS]], or [[END SCENE]].
        """

        return generate_message(
            self.client,
            [{"role": "system", "content": prompt.strip()}],
            max_tokens=400
        )

    def query_memories(self, query_embedding, top_k=5):
        relevant = [
            (m["memory"], self._cosine_similarity(query_embedding, m["embedding"]))
            for m in self.long_term_memory if m["embedding"]
        ]
        return [m[0] for m in sorted(relevant, key=lambda x: x[1], reverse=True)[:top_k]]

    def to_system_message(self, global_state, relevant_memories=[]):
        return {
            "role": "system",
            "content": f"""
            You are {self.name}, a {self.role}.
            Personality: {self.personality}.
            Goals: {', '.join(self.goals)}.
            Ethics: {self.ethics}.
            Recent Memories: {'; '.join(relevant_memories) if relevant_memories else 'None'}.
            Current World Events: {'; '.join(global_state.get_recent_events())}.
            """
        }
