import unittest
from unittest.mock import patch, Mock
from copy import deepcopy
import requests

from graph import weather_agent
from components.helper_functions import classify_temperature, format_local_time
from components.nodes import generate_weather_info, fetch_weather_data

# Fictional observations for a reproducible demonstration, never live readings.
LOCATION = dict(city="Example City", region="Sample Region", country_name="India", latitude=20.0,
                longitude=78.0, utc_offset="+0530", timezone="Asia/Kolkata")
WEATHER = dict(latitude=20.0, longitude=78.0, timezone="GMT", utc_offset_seconds=0,
               current_weather_units=dict(time="iso8601", temperature="°C", windspeed="km/h",
                                          winddirection="°", weathercode="wmo code"),
               current_weather=dict(time="2026-01-01T05:00", temperature=24, windspeed=12,
                                    winddirection=90, is_day=1, weathercode=2))


def response(payload):
    reply = Mock()
    reply.json.return_value = payload
    return reply


def demo(location=LOCATION, weather=WEATHER):
    with patch("components.nodes.requests.get", side_effect=[response(location), response(weather)]) as get:
        result = weather_agent.invoke({"name": "Student"})
        return result, get.call_args_list


class WeatherTests(unittest.TestCase):
    def test_graph(self):
        result, calls = demo(dict(LOCATION, ip="excluded"))
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1].kwargs["params"]["latitude"], 20.0)
        self.assertNotIn("ip", result["location_data"])
        for expected in ("Example City", "10:30", "comfortable", "12 km/h", "Partly cloudy"):
            self.assertIn(expected, result["weather_info"])

    def test_thresholds(self):
        self.assertEqual([classify_temperature(t) for t in (-5, 0, 10, 18, 26, 32)],
                         ["cold", "cold", "cool", "comfortable", "warm", "hot"])

    def test_offset(self):
        self.assertIn("23:30", format_local_time("2026-01-01T03:00Z", "-03:30"))

    def test_night(self):
        weather = deepcopy(WEATHER)
        weather["current_weather"].update(is_day=0, weathercode=888, temperature=0)
        text = demo(weather=weather)[0]["weather_info"]
        for part in ("Good evening", "Weather code 888", "cold"):
            self.assertIn(part, text)

    def test_invalid_location(self):
        for location in ({}, dict(LOCATION, latitude=100), dict(LOCATION, utc_offset="+0965")):
            with self.assertRaisesRegex(ValueError, "Invalid Location"):
                demo(location=location)

    def test_invalid_weather(self):
        with self.assertRaisesRegex(ValueError, "Invalid Weather"):
            demo(weather={})

    def test_missing_state(self):
        for function in (fetch_weather_data, generate_weather_info):
            with self.assertRaises(ValueError):
                function({})

    def test_backup(self):
        backup = dict(LOCATION, country="India", success=True,
                      timezone={"id": "Asia/Kolkata", "utc": "+05:30"})
        del backup["country_name"]
        with patch("components.nodes.requests.get",
                   side_effect=[requests.HTTPError(), response(backup), response(WEATHER)]):
            result = weather_agent.invoke({"name": "Student"})
        self.assertIn("10:30", result["weather_info"])

    def test_network(self):
        with patch("components.nodes.requests.get", side_effect=requests.Timeout):
            with self.assertRaisesRegex(RuntimeError, "Location unavailable"):
                weather_agent.invoke({"name": "Test"})


if __name__ == "__main__":
    unittest.main()
