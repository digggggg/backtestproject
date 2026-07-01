import ast
import pandas as pd

def backtest_mean(entry_threshold=0.35):
    candles_df = pd.read_csv("data/politics_candlesticks.csv")
    markets_df = pd.read_csv("data/politics_markets.csv")[["ticker", "result"]]

    # Parse the price dict and extract close price
    def parse_close(price_str):
        try:
            d = ast.literal_eval(price_str)
            return float(d.get("close_dollars", float("nan")))
        except Exception:
            return float("nan")

    candles_df["close"] = candles_df["price"].apply(parse_close)
    candles_df = candles_df.dropna(subset=["close"])
    candles_df = candles_df.sort_values(["ticker", "end_period_ts"])

    # Strategy: for each market, enter on first candle if below threshold,
    # then exit at the first candle where price rises by 4 cents, else settle
    results = []
    for ticker, group in candles_df.groupby("ticker"):
        group = group.sort_values("end_period_ts").reset_index(drop=True)
        entry_price = group.loc[0, "close"]
        if entry_price >= entry_threshold or entry_price == .01:
            continue

        exit_price = None
        for close in group.loc[1:, "close"]:
            if close >= entry_price + 0.04:
                exit_price = close
                break

        market_result = markets_df.loc[markets_df["ticker"] == ticker, "result"]
        if market_result.empty:
            continue
        result = market_result.values[0]

        if exit_price is not None:
            payout = exit_price
            exit_type = "sold"
        else:
            payout = 1.0 if result == "yes" else 0.0
            exit_type = "settled"

        shares = 100
        results.append({"ticker": ticker, "entry_price": entry_price, "exit_price": payout, "result": result, "exit_type": exit_type, "shares": shares, "pnl": (payout - entry_price) * shares})

    df = pd.DataFrame(results)

    print(f"Threshold:    ${entry_threshold:.2f}")
    sold = df[df["exit_type"] == "sold"]
    settled = df[df["exit_type"] == "settled"]
    print(f"Threshold:    ${entry_threshold:.2f}")
    print(f"Trades:       {len(df)}")
    print(f"Exited early: {len(sold)} ({len(sold)/len(df):.1%})")
    print(f"Settled:      {len(settled)}")
    print(f"Avg entry:    ${df['entry_price'].mean():.3f}")
    print(f"Avg P&L:      ${df['pnl'].mean():.3f}")
    print(f"Total P&L:    ${df['pnl'].sum():.2f}")
    print(f"Total cost:   ${(df['entry_price'] * df['shares']).sum():.2f}")
    print()
    print(df[["ticker", "entry_price", "exit_price", "exit_type", "result", "pnl"]].to_string(index=False))

# if __name__ == "__main__":
#     backtest_mean(entry_threshold=0.35)
