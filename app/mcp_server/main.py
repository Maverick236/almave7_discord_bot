"""Minimal MCP-like server using FastAPI for local development and testing.

Endpoints:
- GET  /health        -> health check
- GET  /mcp/ping      -> simple ping (returns pong)
- POST /mcp/context   -> accepts a model_name and input payload and echoes a stubbed response
 - POST /mcp/context   -> accepts a model_name and input payload and echoes a
     stubbed response
Run (dev):
    python -m uvicorn app.mcp_server.main:app \
        --reload --port 8000

"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict
import logging

from .adapter_manager import get_adapter_for

logger = logging.getLogger("mcp_server")

app = FastAPI(title="MCP Server (dev)", version="0.1.0")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/mcp/ping")
def ping() -> Dict[str, str]:
    return {"message": "pong"}


class ContextRequest(BaseModel):
    model_name: str
    input: Dict[str, Any] = {}


@app.post("/mcp/context")
def context(req: ContextRequest):
    """Stubbed context handler.

    This endpoint is intentionally minimal. It echoes back the model name
    and returns a placeholder 'output' value. Replace or extend this with
    a real MCP implementation when ready.
    """
    if not req.model_name:
        raise HTTPException(status_code=400, detail="model_name is required")
    logger.info("Received context request", extra={"model_name": req.model_name})
    adapter = get_adapter_for(req.model_name)
    # delegate to adapter
    out = adapter.generate(req.model_name, req.input or {})
    return {
        "model": req.model_name,
        "received_input_keys": list(req.input.keys()),
        "output": out,
    }
