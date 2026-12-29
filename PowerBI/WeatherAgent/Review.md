# WeatherAgent | Power BI walkthrough

Open the PBIP file from the extracted folder in Power BI Desktop. Choose Home → Refresh, wait for the tables to load, then Save As a PBIX if needed. No web connection, credentials or local data path is needed for refresh.

## Demonstration

The snapshot comes from the Weather Agent simulation in build_dashboards.py. No IP address or API credential is stored. The model has one row for each city × scenario × local hour. Select a sky condition in the ring chart or a temperature band in the treemap to explore the matching readings. Select it again to clear the selection.

1. Clear all filters. Check 288 readings, including 23 hot observations.
2. Select Pune, Fair and 14:00. The mean temperature should read 33.8°C. Switch to Windy to compare.
3. On the second page, inspect the weather descriptions and classifications. The agent makes provider codes easier to interpret and standardizes time and units. The scenarios are deliberately constructed and have no forecasting value.

## Data model

- Locations[CityKey] (one) filters Readings[CityKey FK] (many).
- Conditions[WeatherKey] (one) filters Readings[WeatherKey FK] (many).
- Clock[HourKey] (one) filters Readings[HourKey FK] (many).

Power Query decodes an embedded, deflated JSON snapshot in each table and assigns explicit data types using en-US. This is a fixed snapshot. Refresh reads the bundled rows. To update them, regenerate the source data and rebuild the project.

## Measures and review notes

### Observations

One observation per city, scenario and local hour.

~~~dax
Observations = COUNTROWS(Readings)
~~~

### Mean temperature

Mean of visible readings in Celsius.

~~~dax
Mean temperature = AVERAGE(Readings[Temperature])
~~~

### Peak temperature

Highest visible hourly reading.

~~~dax
Peak temperature = MAX(Readings[Temperature])
~~~

### Mean wind

Average wind speed in km/h.

~~~dax
Mean wind = AVERAGE(Readings[Wind speed])
~~~

### Peak wind

Maximum simulated wind, in km/h.

~~~dax
Peak wind = MAX(Readings[Wind speed])
~~~

### Temperature span

Select one city and scenario to interpret this as a daily range.

~~~dax
Temperature span = MAX(Readings[Temperature]) - MIN(Readings[Temperature])
~~~

### Hot readings

The agent classifies readings of at least 32 degrees Celsius as hot.

~~~dax
Hot readings = COALESCE(CALCULATE([Observations], KEEPFILTERS(Readings[Temperature] >= 32)), 0)
~~~

### Hot share

Fraction classified as hot. This is not a safety threshold.

~~~dax
Hot share = DIVIDE([Hot readings], [Observations])
~~~

### Wind vs fair

Wind difference against fair conditions with other filters retained.

~~~dax
Wind vs fair = [Mean wind] - CALCULATE([Mean wind], REMOVEFILTERS(Conditions), Conditions[Scenario] = "Fair")
~~~

## Audit files

SourceTables contains readable copies of the exact rows embedded in Power Query. Each CSV corresponds to a model table. The files are included for review and are not refresh dependencies. Editing a CSV does not change the embedded snapshot. To replace it manually in Desktop, choose Transform data and replace the Source step in the matching table with a CSV using the same header names and types.

The report files were generated programmatically. Structural checks covered Microsoft report schemas, model deserialization, links from visual fields to the model and data totals. The project still needs a Power BI Desktop refresh and visual review. The documented results are data checks and do not imply that DAX was executed here.
