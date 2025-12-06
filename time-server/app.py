# time-server/app.py
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from datetime import datetime
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
import pytz

app = FastAPI(title="Time Server")

@app.get("/time")
def get_time(city: str = Query(...)):
    try:
        geolocator = Nominatim(user_agent="time_server")
        location = geolocator.geocode(city)

        if not location:
            return JSONResponse({"error": "City not found"}, status_code=400)

        tf = TimezoneFinder()
        timezone_str = tf.timezone_at(lng=location.longitude, lat=location.latitude)

        if not timezone_str:
            return JSONResponse({"error": "Timezone not found"}, status_code=400)

        timezone = pytz.timezone(timezone_str)
        local_time = datetime.now(timezone).strftime("%Y-%m-%d %H:%M:%S")

        return {
            "city": city,
            "time": local_time,
            "timezone": timezone_str
        }

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
