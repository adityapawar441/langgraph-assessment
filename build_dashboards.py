"""Replay the real graphs with fabricated API responses, never live credentials."""
from copy import deepcopy
from pathlib import Path
import json
import math
import sys
import subprocess
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"


def weather():
    sys.path.insert(0, str(ROOT / "assignment_1/weather_agent"))
    from test_weather import LOCATION, WEATHER, demo
    places = [
        ("Pune", "Maharashtra", "India", 18.52, 73.86, "+0530", "Asia/Kolkata", 27, 7),
        ("London", "England", "UK", 51.51, -0.13, "+0000", "Europe/London", 9, 4),
        ("New York", "New York", "USA", 40.71, -74.01, "-0500", "America/New_York", 4, 5),
        ("Dubai", "Dubai", "UAE", 25.20, 55.27, "+0400", "Asia/Dubai", 30, 6),
    ]
    from datetime import datetime, timedelta
    from components.helper_functions import get_weather_description, classify_temperature
    rows = []
    for city, region, country, lat, lon, offset, zone, mean, swing in places:
        loc = dict(LOCATION, city=city, region=region, country_name=country,
                   latitude=lat, longitude=lon, utc_offset=offset, timezone=zone)
        minutes = (int(offset[1:3])*60 + int(offset[3:])) * (-1 if offset[0]=='-' else 1)
        for scenario, delta, base in [("Fair", 0, 7), ("Rain", -4, 15), ("Windy", -2, 30)]:
            for hour in range(24):
                response = deepcopy(WEATHER)
                response.update(latitude=lat, longitude=lon)
                w = response["current_weather"]
                temp = round(mean + delta + swing*math.cos((hour-15)*math.pi/12), 1)
                speed = round(base + 6*math.sin((hour-9)*math.pi/12)+2*math.cos(hour*1.3), 1)
                code = {"Fair": 0 if hour < 12 else 2, "Rain": 63 if 10<=hour<=16 else 51,
                        "Windy": 3}[scenario]
                utc = datetime(2026, 1, 15, hour) - timedelta(minutes=minutes)
                w.update(time=utc.isoformat(timespec="minutes"), temperature=temp,
                         windspeed=speed, weathercode=code, is_day=int(7<=hour<18))
                report = demo(loc, response)[0]["weather_info"]
                assert city in report and f"{hour:02}:00" in report
                rows.append(dict(city=city, scenario=scenario, hour=hour, temp=temp,
                                 wind=speed, condition=get_weather_description(code),
                                 category=classify_temperature(temp), report=report))
    assert len(rows)==288
    return rows


def stocks():
    sys.path.insert(0, str(ROOT / "assignment_2"))
    from graph import stock_agent
    import pandas as pd
    dates = pd.bdate_range("2026-01-05", periods=80)
    rows = []
    for symbol, base in [("ALFA", 110), ("BETA", 75), ("NOVA", 163)]:
        for scenario, drift in [("Rising", .34), ("Range", 0), ("Falling", -.34)]:
            scale = base/100
            closes = [round(base+scale*(drift*i+2*math.sin(.6*i)+1.7*math.cos(i*1.72)
                      +.6*math.sin(i*base/17)), 2) for i in range(80)]
            prices = pd.DataFrame({"Close": closes}, index=dates)
            for day in dates[-40:]:
                sample=prices.loc[day-pd.Timedelta(days=59):day]
                with patch("graph.yf.Ticker") as provider:
                    provider.return_value.history.return_value=sample
                    result=stock_agent.invoke({"ticker":symbol})
                rows.append(dict(symbol=symbol, scenario=scenario, date=str(day.date()),
                                 close=result["closes"].iloc[-1], sessions=len(sample),
                                 **{k:result[k] for k in ("sma10","sma20","rsi14","signal","reason","report")}))
    assert len(rows)==360 and {r['signal'] for r in rows}=={"BUY","SELL","HOLD"}
    return rows


if __name__ == "__main__":
    # Isolate the two starter modules that are both named graph.py.
    if len(sys.argv)==1:
        for name in ("weather", "stocks"):
            subprocess.run([sys.executable, __file__, name], check=True)
    else:
        name=sys.argv[1]
        data={"weather":weather, "stocks":stocks}[name]()
        DOCS.mkdir(exist_ok=True)
        (DOCS / (name+"-data.js")).write_text(
            "const DATA="+json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",",":"))+";\n",
            encoding="utf-8")
        print(name, len(data))
