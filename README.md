# LangGraph assessment

## Power BI Desktop reports

- **Weather Agent** · [Download the Power BI project](https://github.com/adityapawar441/langgraph-assessment/raw/refs/heads/main/PowerBI/WeatherAgent.zip) · [Walkthrough and DAX](PowerBI/WeatherAgent/Review.md)
- **Stock Market Analysis Agent** · [Download the Power BI project](https://github.com/adityapawar441/langgraph-assessment/raw/refs/heads/main/PowerBI/StockAgent.zip) · [Walkthrough and DAX](PowerBI/StockAgent/Review.md)

Extract the entire ZIP, open the **.pbip** file in a current version of Power BI Desktop and choose **Home → Refresh**. Keep the Report and SemanticModel folders beside the project file. Each report has two pages, four slicers per page, DAX measures and an embedded Power Query snapshot. No external data credentials are required.

The projects have passed structural and data checks. Desktop rendering and execution of DAX still need to be verified in Power BI Desktop.

## Browser version

[**Weather dashboard**](https://adityapawar441.github.io/langgraph-assessment/) · [**Stock dashboard**](https://adityapawar441.github.io/langgraph-assessment/stocks.html)

The dashboards replay outputs of the two LangGraph workflows using simulated inputs. They require no credentials or backend. Run `python build_dashboards.py` in the project environment to regenerate the browser files. The generation script replaces network calls with deterministic fixtures and checks output counts and signal coverage.

- Weather compares 24 hours across four cities and three scenarios. Switch units, change the hour and compare wind and temperature. The location and weather readings are simulated.
- Stocks compares three fictional tickers across three trends and 40 displayed sessions per trend. Earlier prices initialize the indicators. The slider shows why the workflow changes its signal or holds it steady.
- Open `docs/index.html` or `docs/stocks.html` locally. Each view supports CSV downloads and includes the underlying report. Publish the docs directory with GitHub Pages.

**Aditya Pawar** · Two Python workflows with executed notebooks, live provider checks and offline regression tests.

| Assignment | Demonstration | Code |
| --- | --- | --- |
| 1. Debug the Weather Agent | [Debugging report and outputs](assignment_1/weather_agent_debug.ipynb) | [Weather Agent](assignment_1/weather_agent/) |
| 2. Build the Stock Market Analysis Agent | [Indicators, signals and failure cases](assignment_2/stock_analysis.ipynb) | [Stock Agent](assignment_2/) |

## Quick start

Tested with Python 3.13. Run from the repository root in Windows PowerShell.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python assignment_1/weather_agent/main.py
.\.venv\Scripts\python assignment_2/main.py AAPL
.\.venv\Scripts\python -m jupyter lab
~~~

On macOS or Linux, use python3 to create the environment and .venv/bin/python for the remaining commands. Start each notebook in its own kernel from its containing folder. Run all cells in order. Saved outputs are available directly on GitHub.

## Weather Agent

The graph looks up approximate location from the internet connection, requests current conditions from Open-Meteo, then formats local time, temperature, wind and a weather description. The name stays local. The IP lookup uses ipapi.co, with ipwho.is as a fallback on request failures. The weather provider receives latitude and longitude. VPNs and network routing can affect the city returned. The notebook shows an illustrative location and suppresses the live location. No API keys are required.

## Stock Market Analysis Agent

The graph validates a ticker, requests adjusted daily closing prices through yfinance, calculates the latest 10- and 20-session simple moving averages and Wilder RSI over 14 changes, then generates a report. The window spans **60 calendar days** ending today. The actual count depends on trading days. At least 20 valid observations are required.

The supplied assessment omitted numerical thresholds. For this exercise, BUY requires SMA10 above SMA20 with RSI strictly between 50 and 70. SELL requires SMA10 below SMA20 with RSI strictly between 30 and 50. Other cases produce HOLD. These labels are illustrative and have no demonstrated predictive value.

## Tests

~~~powershell
.\.venv\Scripts\python assignment_1/weather_agent/test_weather.py
.\.venv\Scripts\python assignment_2/test_stock.py
~~~

The 17 tests use mock responses. They cover the graph paths, state validation, weather fallback, time conversion, threshold boundaries, indicator arithmetic, ticker validation, missing prices and network failures. The CLI demonstrations require internet access. No live service is needed for the test suites.
