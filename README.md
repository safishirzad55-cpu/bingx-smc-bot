ccxt
requests
python-dotenv

import os
import time
import ccxt
import requests
from datetime import datetime, timezone

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not TOKEN or not CHAT_ID:
    raise RuntimeError("Telegram secrets are missing")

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

sent_signals = set()
daily_count = 0
current_day = datetime.now(timezone.utc).date()

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    response = requests.post(
        url,
        data={"chat_id": CHAT_ID, "text": message},
        timeout=20
    )
    response.raise_for_status()

def analyze(symbol):
    candles = exchange.fetch_ohlcv(
        symbol, timeframe="15m", limit=60
    )

    highs = [c[2] for c in candles]
    lows = [c[3] for c in candles]
    price = candles[-1][4]
    candle_time = candles[-1][0]

    previous_high = max(highs[-21:-1])
    previous_low = min(lows[-21:-1])

    if price > previous_high:
        return "LONG", price, candle_time

    if price < previous_low:
        return "SHORT", price, candle_time

    return None

print("BingX signal bot started")

while True:
    today = datetime.now(timezone.utc).date()

    if today != current_day:
        current_day = today
        daily_count = 0
        sent_signals.clear()

    for symbol in symbols:
        if daily_count >= 5:
            break

        try:
            result = analyze(symbol)

            if result:
                direction, price, candle_time = result
                key = (symbol, direction, candle_time)

                if key not in sent_signals:
                    message = (
                        f"BingX Signal\n"
                        f"Symbol: {symbol}\n"
                        f"Direction: {direction}\n"
                        f"Price: {price}\n"
                        f"Timeframe: 15m\n"
                        f"Experimental signal only"
                    )

                    send_telegram(message)
                    sent_signals.add(key)
                    daily_count += 1

            time.sleep(2)

        except Exception as error:
            print(symbol, error)

    time.sleep(60)
import os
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
    response = requests.post(
        url,
        data={"chat_id": CHAT_ID, "text": message},
        timeout=20
    )
    response.raise_for_status()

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

print("BingX bot scan started")

for symbol in symbols:
    try:
        result = analyze(symbol)

        if result:
            direction, price = result
            send_message(
                f"BingX Signal\n{symbol}\n"
                f"{direction}\nPrice: {price}\n"
                "Experimental signal - 15m"
            )

    except Exception as error:
        print(symbol, error)

