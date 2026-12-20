# bingx-smc-botmain.py
import ccxt
import requests
import time
from datetime import datetime, timezone

# Telegram settings
TOKEN = "YOUR_TELEGRAM_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

# BingX public market data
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

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={
        "chat_id": CHAT_ID,
        "text": message
    }, timeout=20)

def analyze(symbol):
    candles = exchange.fetch_ohlcv(
        symbol, timeframe="15m", limit=60
    )

    closes = [c[4] for c in candles]
    highs = [c[2] for c in candles]
    lows = [c[3] for c in candles]

    price = closes[-1]
    previous_high = max(highs[-21:-1])
    previous_low = min(lows[-21:-1])

    if price > previous_high:
        return f"🟢 LONG: {symbol}\nPrice: {price}"

    if price < previous_low:
        return f"🔴 SHORT: {symbol}\nPrice: {price}"

    return None

print("BingX SMC Bot started")

while True:
    for symbol in symbols:
        try:
            signal = analyze(symbol)
            if signal:
                print(signal)
                send_telegram(signal)
            time.sleep(2)
        except Exception as error:
            print(symbol, error)

    time.sleep(60)
