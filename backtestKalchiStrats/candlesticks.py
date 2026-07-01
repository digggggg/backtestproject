# test one market manually
import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv
load_dotenv()
def get_candles():
    api_key = os.getenv("API_KEY")
    BASE = "https://external-api.kalshi.com/trade-api/v2/markets/candlesticks"

    # Grabbing market data
    events_df = pd.read_csv("data/politics_events.csv")
    markets_df = pd.read_csv("data/politics_markets.csv")
    settled = markets_df[markets_df["status"] == "finalized"]["ticker"].tolist()

    # params and headers
    start_ts = 1704067200
    end_ts = int(pd.Timestamp.now().timestamp())
    headers = {"Authorization": f"Bearer {api_key}"}

    BATCH_SIZE = 10
    all_candles = []

    for i in range(0, len(settled), BATCH_SIZE):
        batch = ",".join(settled[i:i + BATCH_SIZE])
        params = {"start_ts": start_ts, "end_ts": end_ts, "limit": 200, "period_interval": 1440, "market_tickers": batch}
        r = requests.get(BASE, params=params, headers=headers)
        print(f"Batch {i // BATCH_SIZE + 1}: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            for market in data.get("markets", []):
                for candle in market.get("candlesticks", []):
                    candle["ticker"] = market["market_ticker"]
                    all_candles.append(candle)
        else:
            print(r.text[:500])
        time.sleep(.5)

    print(f"Total candlesticks fetched: {len(all_candles)}")
    pd.DataFrame(all_candles).to_csv("data/politics_candlesticks.csv", index=False)
