import os
import time
import ccxt
import requests
from datetime import datetime, timezone

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not TOKEN or not CHAT_ID:
    raise RuntimeError("Telegram secrets missing")

exchange = ccxt.bingx({
    "enableRateLimit": True,
    "options": {"defaultType": "swap"}
})

symbols = [
    "BTC/USDT:USDT",
    "ETH/USDT:USDT",
    "BNB/USDT:USDT",
    "SOL/USDT:USDT",
    "XRP/USDT:USDT"
]

def send_message(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    r = requests.post(url, data={
        "chat_id": CHAT_ID,
        "text": message
    }, timeout=20)
    r.raise_for_status()

def analyze(symbol):
    candles = exchange.fetch_ohlcv(
        symbol, timeframe="15m", limit=60
    )

    highs = [c[2] for c in candles]
    lows = [c[3] for c in candles]
    price = candles[-1][4]

    previous_high = max(highs[-21:-1])
    previous_low = min(lows[-21:-1])

    if price > previous_high:
        return "LONG", price

    if price < previous_low:
        return "SHORT", price

    return None

print("BingX bot started")

while True:
    for symbol in symbols:
        try:
            result = analyze(symbol)
            if result:
                direction, price = result
                send_message(
                    f"BingX Signal\n{symbol}\n"
                    f"{direction}\nPrice: {price}\n"
                    "15m - Experimental"
                )
            time.sleep(2)
        except Exception as e:
            print(symbol, e)

    time.sleep(60)
