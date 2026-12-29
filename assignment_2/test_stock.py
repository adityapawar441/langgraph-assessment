import unittest
from unittest.mock import patch
import pandas as pd
from graph import indicators, recommend, stock_agent, wilder_rsi


def example_prices():
    return pd.DataFrame({"Close": [100 + (i % 4) + i * .3 for i in range(40)]},
                        index=pd.bdate_range("2025-03-03", periods=40))


class StockTests(unittest.TestCase):
    def test_moving_averages(self):
        values = indicators({"closes": pd.Series(range(1, 21))})
        self.assertEqual(values["sma10"], 15.5)
        self.assertEqual(values["sma20"], 10.5)

    def test_wilder_smoothing(self):
        # Seven gains and seven losses seed equal averages. A gain of 2 follows.
        close = pd.Series([10, 11] * 7 + [10, 12])
        self.assertAlmostEqual(wilder_rsi(close), 100 * 8.5 / 15)

    def test_rsi_limits(self):
        for series, expected in [(range(20), 100), (range(20, 0, -1), 0), ([9]*20, 50)]:
            self.assertEqual(wilder_rsi(pd.Series(series)), expected)

    def test_recommendation(self):
        for short, rsi, expected in [(11, 60, "BUY"), (9, 40, "SELL"), (10, 60, "HOLD"),
                                     (9, 30, "HOLD"), (11, 70, "HOLD"), (11, 50, "HOLD")]:
            self.assertEqual(recommend(dict(sma10=short, sma20=10, rsi14=rsi))["signal"], expected)

    @patch("graph.yf.Ticker")
    def test_graph(self, api):
        history = api.return_value.history
        history.return_value = example_prices().iloc[::-1]
        result = stock_agent.invoke({"ticker": " aapl "})
        args = history.call_args.kwargs
        self.assertEqual((args["end"] - args["start"]).days, 60)
        self.assertTrue(result["closes"].index.is_monotonic_increasing)
        self.assertIn("AAPL", result["report"])
        self.assertIn(result["signal"], result["report"])

    @patch("graph.yf.Ticker")
    def test_invalid_input(self, api):
        for symbol in ("", "A B", "!"):
            with self.assertRaises(ValueError):
                stock_agent.invoke({"ticker": symbol})
        api.assert_not_called()

    @patch("graph.yf.Ticker")
    def test_bad_data(self, api):
        for data in [pd.DataFrame(), example_prices().head(19), pd.DataFrame({"Close": [-1]*25})]:
            api.return_value.history.return_value = data
            with self.assertRaises(ValueError):
                stock_agent.invoke({"ticker": "TEST"})

    @patch("graph.yf.Ticker", side_effect=TimeoutError)
    def test_timeout(self, api):
        with self.assertRaisesRegex(RuntimeError, "Could not retrieve"):
            stock_agent.invoke({"ticker": "TEST"})


if __name__ == "__main__":
    unittest.main()
