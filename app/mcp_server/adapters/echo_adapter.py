from .base import ModelAdapter
from typing import Any, Dict


class EchoAdapter(ModelAdapter):
    """Simple adapter that echoes back the input for testing.

    Useful for local development when you don't want to call external model APIs.
    """

    def generate(self, model_name: str, input: Dict[str, Any]) -> Dict[str, Any]:
        # Provide a predictable structure similar to a model response
        prompt = input.get("prompt") if isinstance(input, dict) else str(input)
        return {
            "model": model_name,
            "type": "echo",
            "text": f"ECHO: {prompt}",
            "raw_input": input,
        }
