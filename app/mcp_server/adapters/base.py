from typing import Any, Dict


class ModelAdapter:
    """Abstract adapter interface. Implementations should provide `generate`.

    generate should accept model_name and an input dict and return a JSON-serializable
    dictionary describing the model output.
    """

    def generate(self, model_name: str, input: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError()
