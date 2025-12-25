import os
from typing import Any, Dict
from .base import ModelAdapter

# openai may not be installed in the test environment; declare as Any to appease type
# checkers and allow assignment to None when import fails.
openai: Any = None
try:
    import openai as _openai
    openai = _openai
except Exception:  # pragma: no cover - openai may not be installed in test env
    openai = None


class OpenAIAdapter(ModelAdapter):
    """Adapter for OpenAI API (ChatCompletion or Completion).

    Behavior:
    - Reads API key from OPENAI_API_KEY environment variable if not provided.
    - If `model_name` starts with 'gpt', uses ChatCompletion; otherwise falls
      back to text Completion.
    - Returns a JSON-serializable dict. If `openai` package is missing or no
      API key is set, returns an error dict instead of raising.
    """

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if openai and self.api_key:
            openai.api_key = self.api_key

    def generate(self, model_name: str, input: Dict[str, Any]) -> Dict[str, Any]:
        if openai is None:
            return {"error": "openai package not installed"}
        if not self.api_key:
            return {"error": "OPENAI_API_KEY not configured"}

        prompt = input.get("prompt", "") if isinstance(input, dict) else str(input)
        try:
            if model_name.startswith("gpt"):
                resp = openai.ChatCompletion.create(
                    model=model_name, messages=[{"role": "user", "content": prompt}]
                )
                # convert response to JSON-friendly dict
                raw = getattr(resp, "to_dict", lambda: dict(resp))()
                text = raw.get("choices", [{}])[0].get("message", {}).get("content")
            else:
                resp = openai.Completion.create(
                    model=model_name, prompt=prompt, max_tokens=256
                )
                raw = getattr(resp, "to_dict", lambda: dict(resp))()
                text = raw.get("choices", [{}])[0].get("text")

            return {"type": "openai", "text": text, "raw": raw}
        except Exception as exc:
            return {"error": str(exc)}
