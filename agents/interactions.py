from utilities.openai_utils import generate_message
from colorama import Fore, Style
from typing import List
from agents.base_agent import BaseAgent

def contains_termination_signal(message):
    termination_signals = ["let's end this", "we're done here", "end of discussion"]
    return any(signal in message.lower() for signal in termination_signals)

def has_low_diversity(conversation_log, threshold=0.5):
    unique_messages = set(msg for _, msg in conversation_log)
    diversity_ratio = len(unique_messages) / len(conversation_log)
    return diversity_ratio < threshold

def user_interrupt():
    user_input = input("Type 'stop' to end the conversation: ")
    return user_input.strip().lower() == "stop"

def is_goal_reached(conversation_log, goal):
    for _, message in conversation_log:
        if goal.lower() in message.lower():
            return True
    return False

def is_repetitive(last_message, new_message):
    return last_message.strip().lower() == new_message.strip().lower()

def agent_to_agent_interaction(agent_a: BaseAgent, agent_b: BaseAgent, topic: str, global_state) -> tuple[str, str]:
    response_a = agent_a.respond_to(topic, global_state)
    message_a = response_a["response_text"]
    global_state.add_event(f"{agent_a.name}: {message_a}")
    agent_a.add_memory({"role": "assistant", "content": message_a})

    response_b = agent_b.respond_to(f"{agent_a.name}: {message_a}", global_state)
    message_b = response_b["response_text"]
    global_state.add_event(f"{agent_b.name}: {message_b}")
    agent_b.add_memory({"role": "assistant", "content": message_b})

    return message_a, message_b

def multi_agent_interaction(agents: List[BaseAgent], topic: str, global_state, client, max_turns=5, goal=None):
    current_turn = 0
    last_message = topic
    conversation_log = []

    assert global_state is not None, "global_state is None. Ensure it is instantiated and passed correctly."
    print(f"Debug: Global State at start: {global_state.shared_knowledge}")

    while current_turn < max_turns:
        for agent in agents:
            response = agent.respond_to(last_message, global_state)

            if not isinstance(response, dict):
                response = {
                    "response_text": str(response),
                    "intent": "Unknown",
                    "stop_token": "[[CONTINUE]]"
                }

            msg = response.get("response_text", "")
            intent = response.get("intent", "Unknown")
            stop = response.get("stop_token", "[[CONTINUE]]")

            if stop == "[[PASS]]":
                print(f"{agent.color}{agent.name} passes this turn.{Style.RESET_ALL}")
                continue

            print(f"{agent.color}{agent.name} ({intent}): {msg}{Style.RESET_ALL}")
            conversation_log.append((agent.name, msg))

            agent.add_memory({"role": "assistant", "content": msg})
            global_state.add_event(f"{agent.name}: {msg}")

            if stop == "[[END SCENE]]":
                print(f"{agent.name} ended the scene.")
                return conversation_log
            if contains_termination_signal(msg):
                print(f"{agent.name} triggered a termination signal.")
                return conversation_log
            if is_repetitive(last_message, msg):
                print("Repetitive conversation detected. Ending discussion.")
                return conversation_log
            if goal and is_goal_reached(conversation_log, goal):
                print("Goal achieved. Conversation ends.")
                return conversation_log

            last_message = msg

        current_turn += 1

    print("Maximum turns reached. Ending the conversation.")
    return conversation_log
