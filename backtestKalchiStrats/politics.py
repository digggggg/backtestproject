import requests
import time
import pandas as pd
# from dotenv import load_dotenv
# load_dotenv()
def query_politics():
    # Step 1: Get all events, filter by category
    politics_events = []
    cursor = None
    BASE = "https://external-api.kalshi.com/trade-api/v2"
    max_pages = 5
    page = 0
    while page < max_pages:
        params = {"limit": 200, "status": "settled"}
        if cursor:
            params["cursor"] = cursor
        resp = requests.get(f"{BASE}/events", params=params).json()
        if "events" not in resp:
            print("Unexpected response:", resp)
            break
        for event in resp["events"]:
            if event.get("category") == "Politics":
                politics_events.append(event)
        cursor = resp.get("cursor")
        page += 1
        print(f"page {page}...")
        if not cursor:
            break
        time.sleep(.5)
    pd.DataFrame(politics_events).to_csv("data/politics_events.csv", index=False)

    # Step 2: Get markets for each politics event
    markets = []
    time.sleep(10)
    print(f"Total Events: {len(politics_events)}")
    for event in politics_events:
        cursor = None
        while True:
            params = {"event_ticker": event["event_ticker"], "limit": 200}
            if cursor:
                params["cursor"] = cursor
            resp = requests.get(f"{BASE}/markets", params=params).json()
            if "error" in resp:
                if resp["error"].get("code") == "too_many_requests":
                    time.sleep(2)
                    continue
                print("Error:", resp)
                break
            if "markets" not in resp:
                print("Unexpected response:", resp)
                break
            markets.extend(resp["markets"])
            cursor = resp.get("cursor")
            if not cursor:
                break
    pd.DataFrame(markets).to_csv("data/politics_markets.csv", index=False)
