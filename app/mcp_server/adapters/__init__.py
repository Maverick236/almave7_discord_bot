"""Adapters package for MCP server.

Adapters implement a simple `generate(model_name, input)` contract and return
JSON-serializable outputs. Add more adapters (OpenAI, local runner) as needed.
"""

from .base import ModelAdapter
from .echo_adapter import EchoAdapter
from .openai_adapter import OpenAIAdapter

__all__ = ["ModelAdapter", "EchoAdapter", "OpenAIAdapter"]
