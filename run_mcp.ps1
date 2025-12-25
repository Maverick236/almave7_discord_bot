# Run the MCP dev server with Uvicorn (PowerShell)
Set-Location $PSScriptRoot
python -m uvicorn app.mcp_server.main:app --reload --port 8000
