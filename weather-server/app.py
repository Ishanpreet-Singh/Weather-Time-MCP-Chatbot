# weather-server/app.py
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import requests

app = FastAPI(title="Weather Server")

@app.get("/weather")
def get_weather(city: str = Query(...)):
    try:
        url = f"https://wttr.in/{city}?format=j1"
        r = requests.get(url, timeout=10)
        data = r.json()

        current = data["current_condition"][0]

        return {
            "city": city,
            "temperature": current["temp_C"],
            "feels_like": current["FeelsLikeC"],
            "description": current["weatherDesc"][0]["value"]
        }
    
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
