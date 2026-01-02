tool_schemas = [
    {
        "type": "function",
        "function": {
            "name": "agent_response",
            "description": "Structured agent response with intent, stop token, and optional debug metadata",
            "parameters": {
                "type": "object",
                "properties": {
                    "response_text": {
                        "type": "string",
                        "description": "What the agent says or narrates"
                    },
                    "intent": {
                        "type": "string",
                        "description": "The intent or purpose of the response, e.g., Inquire, Reflect, Threaten"
                    },
                    "stop_token": {
                        "type": "string",
                        "description": "Signals conversation control like [[CONTINUE]], [[PASS]], [[END_SCENE]]"
                    },
                    "debug": {
                        "type": "object",
                        "description": "Optional debug metadata for developers",
                        "properties": {
                            "confidence": {"type": "number"},
                            "memory_used": {"type": "array", "items": {"type": "string"}},
                            "agenda_alignment": {"type": "string"}
                        }
                    }
                },
                "required": ["response_text", "intent", "stop_token"]
            }
        }
    }
]
