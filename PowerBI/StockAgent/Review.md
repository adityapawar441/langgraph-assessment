# StockAgent | Power BI walkthrough

Open the PBIP file from the extracted folder in Power BI Desktop. Choose Home → Refresh, wait for the tables to load, then Save As a PBIX if needed. No web connection, credentials or local data path is needed for refresh.

## Demonstration

The stock graph in build_dashboards.py consumes synthetic adjusted prices. Python computes rolling averages and Wilder RSI before report filters are applied. This preserves the history that would be lost if a one-day selection were used to calculate the moving averages. DAX evaluates the decision rule independently.

1. Check 360 signals with filters cleared, split into 144 BUY, 72 HOLD and 144 SELL.
   Select a segment of the signal ring to compare tickers. Select it again to clear the filter.
2. Select ALFA and Rising on page 2. Inspect the moving averages and change the trend to Falling.
3. Check Rule mismatches for each path. The target is zero. A correct implementation of illustrative thresholds is not evidence of profitability. The example has no exchange holiday calendar or transaction costs.

## Data model

- Instruments[TickerKey] (one) filters Quotes[TickerKey FK] (many).
- Trends[TrendKey] (one) filters Quotes[TrendKey FK] (many).
- Sessions[SessionKey] (one) filters Quotes[SessionKey FK] (many).

Power Query decodes an embedded, deflated JSON snapshot in each table and assigns explicit data types using en-US. This is a fixed snapshot. Refresh reads the bundled rows. To update them, regenerate the source data and rebuild the project.

## Measures and review notes

### Signals

One output for each ticker, trend and displayed session.

~~~dax
Signals = COUNTROWS(Quotes)
~~~

### BUY count

Counts the selected BUY signals.

~~~dax
BUY count = COALESCE(CALCULATE([Signals], KEEPFILTERS(Quotes[Signal] = "BUY")), 0)
~~~

### HOLD count

Counts the selected HOLD signals.

~~~dax
HOLD count = COALESCE(CALCULATE([Signals], KEEPFILTERS(Quotes[Signal] = "HOLD")), 0)
~~~

### SELL count

Counts the selected SELL signals.

~~~dax
SELL count = COALESCE(CALCULATE([Signals], KEEPFILTERS(Quotes[Signal] = "SELL")), 0)
~~~

### Mean close

Mean adjusted close. Filter one ticker and trend to inspect a single series.

~~~dax
Mean close = AVERAGE(Quotes[Adjusted close])
~~~

### SMA 10

Mean of precomputed ten-session averages. At one session per path this returns the agent value.

~~~dax
SMA 10 = AVERAGE(Quotes[Short average])
~~~

### SMA 20

Mean of precomputed twenty-session averages.

~~~dax
SMA 20 = AVERAGE(Quotes[Long average])
~~~

### RSI 14

Average of the agent’s 14-change Wilder RSI values. The underlying lookback includes warm-up sessions.

~~~dax
RSI 14 = AVERAGE(Quotes[RSI value])
~~~

### Mean spread

Difference between the short and long averages.

~~~dax
Mean spread = [SMA 10] - [SMA 20]
~~~

### Rule mismatches

Recomputes the decision in DAX and counts disagreement with the Python workflow.

~~~dax
Rule mismatches = COALESCE(SUMX(Quotes, VAR Strength = Quotes[RSI value] VAR FastMA = Quotes[Short average] VAR SlowMA = Quotes[Long average] VAR ExpectedLabel = SWITCH(TRUE(), FastMA > SlowMA && Strength > 50 && Strength < 70, "BUY", FastMA < SlowMA && Strength > 30 && Strength < 50, "SELL", "HOLD") RETURN IF(Quotes[Signal] = ExpectedLabel, 0, 1)), 0)
~~~

## Audit files

SourceTables contains readable copies of the exact rows embedded in Power Query. Each CSV corresponds to a model table. The files are included for review and are not refresh dependencies. Editing a CSV does not change the embedded snapshot. To replace it manually in Desktop, choose Transform data and replace the Source step in the matching table with a CSV using the same header names and types.

The report files were generated programmatically. Structural checks covered Microsoft report schemas, model deserialization, links from visual fields to the model and data totals. The project still needs a Power BI Desktop refresh and visual review. The documented results are data checks and do not imply that DAX was executed here.
