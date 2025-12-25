# Local MCP Server (dev)

This is a minimal FastAPI scaffold that provides a small set of endpoints useful
for local development and integration with tooling that expects an MCP-like
server. It is intentionally small so you can extend it into a full Model
Context Protocol server later.

Endpoints
- GET /health — basic health check
- GET /mcp/ping — quick ping/pong
- POST /mcp/context — minimal POST endpoint that accepts a JSON body:

```json
{
  "model_name": "gpt-test",
  "input": {"prompt": "Hello"}
}
```

Run locally (install dependencies first):

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.mcp_server.main:app --reload --port 8000
```

Docker (optional): there's a `Dockerfile` and `docker-compose.yml` included
for convenience. `docker-compose up --build` will run the server on port 8000.
