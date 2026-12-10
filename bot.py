import os
import asyncio
from dotenv import load_dotenv
from google import genai
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, filters)

load_dotenv()
print("1) .env yuklandi. Gemini kaliti bormi:", bool(os.getenv("GEMINI_API_KEY")))

client = genai.Client()
MODEL = "gemini-3.8-flash"   # AI Studio'dagi nom bilan solishtiring

RULES = (
    "You are Honest Study Buddy, a tutor for IT students. "
    "Give hints, not finished homework. "
    "If you are unsure, say so. Never invent sources.\n\n"
)

def ask_ai(text):
    print("3) Gemini'ga so'rov yuborilyapti...")
    reply = client.models.generate_content(model=MODEL, contents=RULES + text)
    print("4) Gemini javob qaytardi")
    return reply.text

async def start(update, context):
    await update.message.reply_text("Salom! Menga o'qishga oid savol bering.")

async def chat(update, context):
    await update.message.reply_text("O'ylayapman...")
    try:
        answer = await asyncio.wait_for(
            asyncio.to_thread(ask_ai, update.message.text), timeout=60)
    except asyncio.TimeoutError:
        print("XATO: Gemini 60 soniyada javob bermadi")
        answer = "AI juda uzoq javob bermadi. Keyinroq urinib ko'ring."
    except Exception as e:
        print("AI XATOSI:", repr(e))
        answer = "AI xatosi: " + str(e)[:300]

    if not answer:
        answer = "AI bo'sh javob qaytardi."

    for i in range(0, len(answer), 4000):
        await update.message.reply_text(answer[i:i + 4000])
    print("5) Javob Telegramga yuborildi")

app = ApplicationBuilder().token(os.environ["TELEGRAM_TOKEN"]).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
print("Bot ishga tushdi, xabar kutyapman...")
app.run_polling()
