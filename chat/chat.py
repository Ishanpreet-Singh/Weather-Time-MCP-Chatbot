# chat/chat.py
import requests
from config import MCP_URL, OLLAMA_MODEL

print("IshBot (MCP Connected). Type 'exit' to quit.\n")

# ----------------------------------------------------
# Send Chat Request to MCP Gateway
# ----------------------------------------------------
def ask_gateway(prompt):
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are IshBot, a friendly assistant created by Ishan. "
                    "You can call time and weather tools via the MCP Gateway. "
                    "If user asks for time or weather, use the tools automatically."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "tool_choice": "auto"
    }

    # Correct endpoint → /api/chat
    r = requests.post(f"{MCP_URL}/api/chat", json=payload, timeout=200)
    data = r.json()

    # MCP Gateway returns {"message": { "content": "..." } }
    if "message" in data:
        return data["message"]["content"]

    # Error handling
    if "error" in data:
        return f"Error: {data['error']}"

    return "Error: Unexpected response format"


# ----------------------------------------------------
# CHAT LOOP
# ----------------------------------------------------
while True:
    msg = input("You: ")

    if msg.lower() == "exit":
        print("Goodbye! 👋")
        break

    response = ask_gateway(msg)
    print(f"IshBot: {response}\n")
