from openai import OpenAI
import json, os
from datetime import datetime

client = OpenAI(api_key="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", base_url="https://api.groq.com/openai/v1")

HISTORY_FILE = "memory.json"
print("=== JDiss AI Agent v4.0 - WITH MEMORY ===")

# Загрузка памяти
if os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        messages = json.load(f)
    print(f"Загрузил память: {len(messages)} сообщений")
else:
    messages = [{"role": "system", "content": "Ты JDiss AI из Вроцлава, мощный AI-агент. Помни все, отвечай дерзко, по-братски, помогай зарабатывать. Дата: "+str(datetime.now())}]

def save_memory():
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

while True:
    q = input("JDiss > ")
    if q.lower() in ["выход", "exit"]:
        save_memory()
        print("Сохранил память! Пока!")
        break
    if not q.strip():
        continue
    if q.startswith("/файл "):
        try:
            path = q[6:].strip()
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()[:3000]
            q = f"Прочитай файл {path}:\n{content}\n\nВопрос: что там?"
            print(f"[Прочитал файл {path}]")
        except Exception as e:
            print(f"Не смог прочитать: {e}")
            continue
    
    messages.append({"role": "user", "content": q})
    try:
        r = client.chat.completions.create(model="openai/gpt-oss-20b", messages=messages)
        ans = r.choices[0].message.content
        print(f"\nAI: {ans}\n")
        messages.append({"role": "assistant", "content": ans})
        save_memory()
    except Exception as e:
        print(f"Ошибка: {e}\n")