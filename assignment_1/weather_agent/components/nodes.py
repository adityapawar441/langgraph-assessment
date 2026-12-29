"""Network boundaries validate responses before updating LangGraph state."""
import requests
from pydantic import ValidationError

from components.config import config
from components.helper_functions import (
    classify_temperature, get_weather_description, get_greeting, format_local_time,
)
from components.schema import LocationData, WeatherData
from components.state import WeatherAgentState


def normalize_backup(raw):
    """Map ipwho.is fields into the same schema as ipapi."""
    zone = raw.get("timezone")
    if not isinstance(zone, dict) or not raw.get("success"):
        raise ValueError("Incomplete backup location")
    return dict(raw, country_name=raw.get("country"), timezone=zone.get("id"),
                utc_offset=zone.get("utc"))


def request_data(service, url, model, params=None, normalize=None):
    try:
        response = requests.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"{service} unavailable. Check connectivity or retry later.") from exc
    try:
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("Expected a JSON object")
        return model.model_validate(normalize(payload) if normalize else payload).model_dump()
    except (ValidationError, ValueError) as exc:
        raise ValueError(f"Invalid {service} response. Check the provider or rate limit.") from exc


def fetch_location_data(state: WeatherAgentState):
    # Discard IP, network and other fields outside the location schema.
    try:
        data = request_data("Location", config.LOCATION_API_URL, LocationData)
    except RuntimeError:
        data = request_data("Location", "https://ipwho.is/", LocationData, normalize=normalize_backup)
    return {"location_data": data}


def fetch_weather_data(state: WeatherAgentState):
    location = state.get("location_data")
    if not location:
        raise ValueError("Location is required before fetching weather.")
    params = {
        "latitude": location["latitude"], "longitude": location["longitude"],
        "current_weather": "true", "timezone": "GMT",
        "temperature_unit": "celsius", "wind_speed_unit": "kmh",
    }
    return {"weather_data": request_data("Weather", config.WEATHER_API_BASE_URL, WeatherData, params)}


def generate_weather_info(state: WeatherAgentState):
    loc, data = state.get("location_data"), state.get("weather_data")
    if not loc or not data:
        raise ValueError("Both location and weather are required.")
    w, units = data["current_weather"], data["current_weather_units"]
    temp = w["temperature"]
    name = state.get("name") or "User"
    lines = [
        f"{get_greeting(w['is_day'])}, {name}!",
        f"Location: {loc['city']}, {loc['region']}, {loc['country_name']}",
        f"Time: {format_local_time(w['time'], loc['utc_offset'])}",
        f"Conditions: {get_weather_description(w['weathercode'])}",
        f"Temperature: {temp:g}{units['temperature']} ({classify_temperature(temp)})",
        f"Wind: {w['windspeed']:g} {units['windspeed']}",
    ]
    return {"weather_info": "\n".join(lines)}
