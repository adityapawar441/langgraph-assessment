import sys
from graph import stock_agent


def main():
    symbol = sys.argv[1] if len(sys.argv) > 1 else input("Ticker: ")
    try:
        print(stock_agent.invoke({"ticker": symbol})["report"])
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
