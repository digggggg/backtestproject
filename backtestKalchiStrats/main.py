import os
from dotenv import load_dotenv
from politics import query_politics
from candlesticks import get_candles
from backtest import backtest_mean
if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("API_KEY")
    # query_politics()
    # get_candles()
    backtest_mean(entry_threshold=0.10)
    pass