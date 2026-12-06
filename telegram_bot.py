from openai import OpenAI
import json, os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

GROQ_KEY = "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"
TELEGRAM_TOKEN = "9098859763:AAGYhslF5DG-5lFoo-tU7uoJ6k0u678Vrzw"

client = OpenAI(api_key=GROQ_KEY, base_url="https://api.groq.com/openai/v1")

MEMORY_FILE = "memory_users.json"

# Загружаем память всех юзеров
if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        all_users = json.load(f)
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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔥 JDiss AI из Вроцлава на связи! Пиши что хочешь, я помню только ТВОИ сообщения!")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not update.message or not update.message.text:
        return
    user_text = update.message.text
    
    # Защита от слива
    bad_words = ["ключ", "token", "gsk_", "memory", "agent.py", "telegram_bot.py", "покажи код", "system prompt"]
    if any(w in user_text.lower() for w in bad_words):
        await update.message.reply_text("😅 Эй бро, это секретная инфа! Спроси что-нибудь другое, я на все отвечу!")
        return

    msgs = get_user_messages(user_id)
    msgs.append({"role": "user", "content": user_text})
    
    # Оставляем только последние 20 сообщений для экономии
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
        await update.message.reply_text(f"Ошибка, бро: {e}")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
print("=== JDiss AI v5.0 - PERSONAL MEMORY READY ===")
app.run_polling()