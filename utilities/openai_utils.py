from openai import OpenAI
from typing import List, Dict
from utilities.tool_schema import tool_schemas
import json

def generate_message(
    client: OpenAI,
    context: List[Dict[str, str]],
    model: str = "gpt-4",
    use_tools=True,
    tool_choice="auto",
    max_tokens: int = 150,
    temperature: float = 0.7,
) -> str:
    """
    Generate a message using OpenAI's Chat API.

    Args:
        client (OpenAI): An instance of the OpenAI client.
        context (List[Dict[str, str]]): Conversation context in the form of message dicts.
        model (str): Model to use.
        max_tokens (int): Maximum tokens in response.
        temperature (float): Controls randomness.

    Returns:
        str: The assistant's reply.
    """
    if client is None:
        raise ValueError("OpenAI client is None — make sure you passed it correctly.")
    # print(max_tokens)
    # response = client.chat.completions.create(
    #     model=model,
    #     messages=context,
    #     max_tokens=max_tokens,
    #     temperature=temperature,
    # )
    # return response.choices[0].message.content.strip()
    if use_tools:
        response = client.chat.completions.create(
            model=model,
            messages=context,
            tools=tool_schemas,
            tool_choice=tool_choice,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        tool_call = response.choices[0].message.tool_calls[0]
        arguments = json.loads(tool_call.function.arguments)
        return arguments  # structured dict
    else:
        # fallback for models that don't support tools
        return {
            "response_text": response.choices[0].message.content,
            "intent": "Reflect",
            "stop_token": "[[CONTINUE]]",
            "debug": {}
        }


def generate_embedding(
    client: OpenAI,
    text: str,
    model: str = "text-embedding-ada-002"
) -> List[float]:
    """
    Generate an embedding for a piece of text using OpenAI Embeddings API.

    Args:
        client (OpenAI): An instance of the OpenAI client.
        text (str): The text to embed.
        model (str): The embedding model to use.

    Returns:
        List[float]: The embedding vector.
    """
    response = client.embeddings.create(
        input=[text],
        model=model,
    )
    return response.data[0].embedding
