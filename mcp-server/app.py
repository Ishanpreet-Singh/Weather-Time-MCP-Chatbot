# mcp-server/app.py
from fastapi import FastAPI, Request
from tools import time_lookup, weather_lookup, llm_chat

app = FastAPI(title="Ishan's MCP Server")


def jsonrpc_response(id, result=None, error=None):
    if error:
        return {"jsonrpc": "2.0", "id": id, "error": error}
    return {"jsonrpc": "2.0", "id": id, "result": result}


@app.post("/mcp/initialize")
async def initialize(request: Request):
    body = await request.json()
    return jsonrpc_response(
        body["id"],
        {
            "protocolVersion": "1.0",
            "serverInfo": {"name": "ishan-mcp-server", "version": "1.0"},
            "tools": [
                {"name": "time_lookup", "description": "Get time for a city"},
                {"name": "weather_lookup", "description": "Get weather for a city"},
                {"name": "llm_chat", "description": "LLM chat via SmolLM2"},
            ],
        },
    )


@app.post("/mcp/listTools")
async def list_tools(request: Request):
    body = await request.json()
    return jsonrpc_response(
        body["id"],
        {"tools": [
            {"name": "time_lookup"},
            {"name": "weather_lookup"},
            {"name": "llm_chat"},
        ]},
    )


@app.post("/mcp/callTool")
async def call_tool(request: Request):
    body = await request.json()
    tool = body["params"]["name"]
    args = body["params"].get("arguments", {}) or {}

    try:
        if tool == "time_lookup":
            return jsonrpc_response(body["id"], time_lookup(args.get("city", "")))
        elif tool == "weather_lookup":
            return jsonrpc_response(body["id"], weather_lookup(args.get("city", "")))
        elif tool == "llm_chat":
            return jsonrpc_response(body["id"], llm_chat(args))
        else:
            return jsonrpc_response(body["id"], error="Unknown tool")
    except Exception as e:
        return jsonrpc_response(body["id"], error=str(e))


@app.post("/api/chat")
async def api_chat(request: Request):
    body = await request.json()

    model = body.get("model", "smollm2")
    messages = body.get("messages", [])
    tool_choice = body.get("tool_choice", "auto")  # reserved for future use

    args = {
        "model": model,
        "messages": messages,
        "tool_choice": tool_choice,
    }

    result = llm_chat(args)

    return {"message": {"role": "assistant", "content": result}}
