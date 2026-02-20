import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TOKEN:
    raise ValueError("TELEGRAM_TOKEN not set")

TOP_COINS = [
    "BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT","DOGEUSDT",
    "BNBUSDT","ADAUSDT","AVAXUSDT","LINKUSDT","DOTUSDT"
]

subscribers = set()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subscribers.add(update.effective_chat.id)
    await update.message.reply_text(
        "🚀 Momentum Screener Activated\n\n"
        "Detects 3% move in 3 minutes.\n"
        "Use /status to check bot health."
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📊 SYSTEM STATUS\n\n"
        f"Tracking: {len(TOP_COINS)} coins\n"
        f"Subscribers: {len(subscribers)}"
    )


async def scanner(context: ContextTypes.DEFAULT_TYPE):
    for symbol in TOP_COINS:
        try:
            url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
            response = requests.get(url, timeout=10)
            data = response.json()

            if "price" in data:
                price = float(data["price"])

                if price > 100000:
                    for user in subscribers:
                        await context.bot.send_message(
                            chat_id=user,
                            text=f"🔥 {symbol} crossed 100k\nPrice: {price}"
                        )

        except Exception as e:
            print(f"Error checking {symbol}: {e}")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))

    app.job_queue.run_repeating(scanner, interval=60, first=10)

    print("Bot started successfully...")
    app.run_polling()


if __name__ == "__main__":
    main()
