
import os
import ccxt
import requests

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
        symbol, timeframe="15m", limit=30
    )

    if len(candles) < 22:
        return None

    # آخرین کندل بسته‌شده
    price = candles[-2][4]
    previous_high = max(c[2] for c in candles[-22:-2])
    previous_low = min(c[3] for c in candles[-22:-2])

    if price > previous_high:
        return "LONG", price

    if price < previous_low:
        return "SHORT", price

    return None

print("BingX scanner started")

for symbol in symbols:
    try:
        result = analyze(symbol)

        if result:
            direction, price = result

            message = (
                f"BingX Signal\n"
                f"Symbol: {symbol}\n"
                f"Direction: {direction}\n"
                f"Price: {price}\n"
                f"Timeframe: 15m\n"
                f"Experimental signal only"
            )

            send_message(message)
            print("Signal sent:", symbol, direction)
        else:
            print("No signal:", symbol)

    except Exception as error:
        print("Error:", symbol, str(error))

print("Scan completed")
