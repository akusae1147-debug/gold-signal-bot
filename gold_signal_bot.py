import os
import time
import schedule
import requests
from telegram import Bot
from telegram.ext import Application, CommandHandler
from openai import OpenAI

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = Bot(token=TELEGRAM_TOKEN)
client = OpenAI(api_key=OPENAI_API_KEY)

def get_signal():
    # Prompt ke GPT untuk analisa singkat BUY/SELL/WATI
    prompt = "Analisa XAUUSD (GOLD) timeframe H1->M15->M5. Berikan 1 sinyal: BUY, SELL, atau WAIT. Singkat + alasan jelas."
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=100
    )
    return response.choices[0].message.content.strip()

def send_signal():
    signal = get_signal()
    bot.send_message(chat_id=CHAT_ID, text=f"📊 XAUUSD Signal:
{signal}")

async def start(update, context):
    await update.message.reply_text("Bot aktif ✅ Ketik /signal untuk cek sinyal sekarang.")

async def signal(update, context):
    sig = get_signal()
    await update.message.reply_text(f"📊 XAUUSD Signal:
{sig}")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("signal", signal))

    # Jadwal auto cek tiap 15 menit
    schedule.every(15).minutes.do(send_signal)

    # Loop schedule di thread terpisah
    import threading
    def run_schedule():
        while True:
            schedule.run_pending()
            time.sleep(5)
    threading.Thread(target=run_schedule, daemon=True).start()

    print("🤖 Bot jalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
