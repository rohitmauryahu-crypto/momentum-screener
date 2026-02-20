import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")

TRIGGER_THRESHOLD = 3.0
CHECK_INTERVAL = 60

SYMBOLS = [
    "BTCUSDT",
    "ETHUSDT",
    "SOLUSDT",
    "XRPUSDT",
    "DOGEUSDT",
    "BNBUSDT",
    "ADAUSDT",
    "AVAXUSDT",
    "LINKUSDT",
    "MATICUSDT"
]

subscribers = set()


def get_3m_change(symbol):
    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": "1m",
        "limit": 3
    }

    r = requests.get(url, params=params, timeout=10)

    if r.status_code != 200:
        return None

    data = r.json()
    if len(data) < 3:
        return None

    open_price = float(data[0][1])
    close_price = float(data[-1][4])

    return ((close_price - open_price) / open_price) * 100


async def scanner(context: ContextTypes.DEFAULT_TYPE):
    for symbol in SYMBOLS:
        try:
            change = get_3m_change(symbol)
            if change is None:
                continue

            if abs(change) >= TRIGGER_THRESHOLD:
                direction = "🚀 Pump" if change > 0 else "🔻 Dump"

                message = (
                    f"{direction} ALERT\n\n"
                    f"{symbol}\n"
                    f"3m Move: {change:.2f}%"
                )

                for chat_id in subscribers:
                    await context.bot.send_message(chat_id=chat_id, text=message)

        except Exception:
            continue


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subscribers.add(update.effective_chat.id)

    message = (
        "📊 Momentum Screener Live\n\n"
        "Detects 3% move in 3 minutes.\n\n"
        "Commands:\n"
        "/status"
    )

    await update.message.reply_text(message)


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        f"System Running\n"
        f"Monitoring {len(SYMBOLS)} symbols\n"
        f"Subscribers: {len(subscribers)}"
    )
    await update.message.reply_text(message)


def main():
    if not TOKEN:
        raise ValueError("TELEGRAM_TOKEN not set")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))

    app.job_queue.run_repeating(scanner, interval=CHECK_INTERVAL, first=10)

    app.run_polling()


if __name__ == "__main__":
    main()
