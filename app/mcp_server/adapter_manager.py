from .adapters import EchoAdapter
from .adapters import OpenAIAdapter


class AdapterManager:
    """Simple manager that selects an adapter by model name prefix.

    For now, any model_name starting with "echo" will use EchoAdapter. This
    can be extended to map model names to OpenAI or other adapters.
    """

    def __init__(self):
        self.adapters = {
            "echo": EchoAdapter(),
            # prefer OpenAI adapter for model names that look like OpenAI models
            "gpt": OpenAIAdapter(),
            "openai": OpenAIAdapter(),
        }

    def select(self, model_name: str):
        # match by prefix
        for prefix, adapter in self.adapters.items():
            if model_name.startswith(prefix):
                return adapter
        # default to echo adapter for safety
        return self.adapters["echo"]


_manager = AdapterManager()


def get_adapter_for(model_name: str):
    return _manager.select(model_name)
