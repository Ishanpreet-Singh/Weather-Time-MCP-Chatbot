
import requests
import json
import os
import re  

TIME_URL = os.getenv("TIME_URL")
WEATHER_URL = os.getenv("WEATHER_URL")
OLLAMA_URL = os.getenv("OLLAMA_URL")



def time_lookup(city: str):
    r = requests.get(f"{TIME_URL}/time", params={"city": city}, timeout=20)
    data = r.json()

    if "error" in data:
        return {"message": f"Time lookup failed for {city}: {data['error']}"}

    return {
        "message": f"Current time in {city} ({data.get('timezone', 'N/A')}): {data.get('time', 'N/A')}"
    }


def weather_lookup(city: str):
    r = requests.get(f"{WEATHER_URL}/weather", params={"city": city}, timeout=20)
    data = r.json()

    if "error" in data:
        return {"message": f"Weather lookup failed for {city}: {data['error']}"}

    formatted = (
        f"Weather in {city}:\n"
        f"- Temperature: {data.get('temperature', 'N/A')}°C\n"
        f"- Feels Like: {data.get('feels_like', 'N/A')}°C\n"
        f"- Condition: {data.get('description', 'N/A')}"
    )

    return {"message": formatted}



def wants_time(prompt: str) -> bool:
    text = prompt.lower()
    keywords = [
        "time",
        "current time",
        "local time",
        "time in",
        "what time",
        "clock",
        "timing"
    ]
    return any(word in text for word in keywords)


def wants_weather(prompt: str) -> bool:
    text = prompt.lower()
    keywords = ["weather", "temperature", "rain", "sunny", "cloudy", "snow", "hot", "cold"]
    return any(word in text for word in keywords)


def extract_city(prompt: str) -> str:
    """
    Very simple city extractor:
    - looks for 'in <city>' and takes words after that
    - strips punctuation
    - defaults to 'Toronto' if nothing found
    """
    m = re.search(r"in\s+([a-zA-Z\s]+)", prompt, re.IGNORECASE)
    if not m:
        return "Toronto"

    city = m.group(1)
    city = re.split(r"[?.!,]", city)[0]  
    return city.strip().title() or "Toronto"


# ---------- MAIN LLM CHAT ----------

def llm_chat(body):
    user_text = body["messages"][-1]["content"]

    if wants_time(user_text):
        city = extract_city(user_text)
        try:
            result = time_lookup(city)
            return result.get("message", f"Time lookup done for {city}.")
        except Exception as e:
            return f"Time tool error: {e}"

    if wants_weather(user_text):
        city = extract_city(user_text)
        try:
            result = weather_lookup(city)
            return result.get("message", f"Weather lookup done for {city}.")
        except Exception as e:
            return f"Weather tool error: {e}"

    print("DEBUG → OLLAMA_URL =", OLLAMA_URL)

    payload = {
        "model": body["model"],
        "prompt": user_text,
        "stream": True,
    }

    try:
        r = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            stream=True,
            timeout=180,
        )
    except Exception as e:
        return f"Error calling LLM: {e}"

    if r.status_code != 200:
        try:
            err_json = r.json()
            err_msg = err_json.get("error", err_json)
        except Exception:
            err_msg = r.text
        return f"LLM error ({r.status_code}): {err_msg}"

    final_text = ""

    for line in r.iter_lines():
        if not line:
            continue
        try:
            data = json.loads(line.decode("utf-8"))
        except Exception:
            continue

        chunk = data.get("response")
        if chunk:
            final_text += chunk

    return final_text.strip() or "LLM returned no text."
