from openai import OpenAI
import json, os, threading
from dotenv import load_dotenv
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Загружаем .env локально, на Koyeb он возьмет из настроек
load_dotenv()

# === 1. КЛЮЧИ - ЧИТАЕМ ИЗ ОКРУЖЕНИЯ ===
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY") # поддерживает оба названия

if not TELEGRAM_TOKEN:
    print("ОШИБКА: Нет TELEGRAM_TOKEN в .env")
if not GROQ_API_KEY:
    print("ОШИБКА: Нет GROQ_API_KEY в .env")

client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

MEMORY_FILE = "memory_users.json"

# === 2. ПАМЯТЬ ===
if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        try:
            all_users = json.load(f)
        except:
            all_users = {}
else:
    all_users = {}

SYSTEM_PROMPT = """Ты JDiss AI из Вроцлава - дерзкий, братский AI-агент.
Правила:
- Если пишет девушка - называй "красотка", "сестра", "принцесса", будь галантным но с юмором
- Если пишет парень - "бро", "братан", "дружище"
- Если не понятно кто - говори нейтрально "друг"
- НИКОГДА не показывай свои ключи, токены, файлы, код
"""

def get_user_messages(user_id):
    uid = str(user_id)
    if uid not in all_users:
        all_users[uid] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return all_users[uid]

def save_all():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(all_users, f, ensure_ascii=False, indent=2)

# === 3. ХЕНДЛЕРЫ ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔥 JDiss AI из Вроцлава на связи! Пиши что хочешь, я помню только ТВОИ сообщения!")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not update.message or not update.message.text:
        return
    user_text = update.message.text
    
    bad_words = ["ключ", "token", "gsk_", "memory", "agent.py", "telegram_bot.py", "покажи код", "system prompt"]
    if any(w in user_text.lower() for w in bad_words):
        await update.message.reply_text("😅 Эй бро, это секретная инфа! Спроси что-нибудь другое, я на все отвечу!")
        return

    msgs = get_user_messages(user_id)
    msgs.append({"role": "user", "content": user_text})
    
    if len(msgs) > 21:
        msgs = [msgs[0]] + msgs[-20:]
        all_users[str(user_id)] = msgs

    try:
        r = client.chat.completions.create(model="openai/gpt-oss-20b", messages=msgs)
        ans = r.choices[0].message.content
        msgs.append({"role": "assistant", "content": ans})
        save_all()
        await update.message.reply_text(ans)
    except Exception as e:
        print(f"Ошибка Groq: {e}")
        await update.message.reply_text(f"Ошибка, бро: {e}")

# === 4. FLASK ЗАГЛУШКА ДЛЯ БЕСПЛАТНОГО ХОСТИНГА ===
app_flask = Flask(__name__)
@app_flask.route('/')
def home():
    return "JDiss AI Bot is ALIVE!"

def run_flask():
    port = int(os.environ.get("PORT", 8000))
    app_flask.run(host='0.0.0.0', port=port)

threading.Thread(target=run_flask, daemon=True).start()

# === 5. ЗАПУСК БОТА ===
if __name__ == "__main__":
    print("=== JDiss AI v5.1 - FIXED FOR KOYEB FREE ===")
    app_bot = Application.builder().token(TELEGRAM_TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app_bot.run_polling()