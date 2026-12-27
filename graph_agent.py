import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

llm = ChatOpenAI(
        model="qwen/qwen3.8-27b",
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
        max_tokens=500,
)
from langchain_core.tools import tool

@tool
def multiply(a: int, b: int) -> int:
    """Умножает два числа."""
    return a * b

from datetime import datetime

@tool
def get_current_time() -> str:
    """Возвращает текущую дату и время."""
    return datetime.now().strftime("%d.%m.%Y %H:%M")
import urllib.request, urllib.parse, json

@tool
def get_weather(city: str) -> str:
    """Возвращает текущую погоду в указанном городе."""
    try:
        q = urllib.parse.quote(city)
        r = urllib.request.Request("https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=51.1079&lon=17.0385", headers={"User-Agent": "jdiss-bot github.com/jdiss"})
        data = json.loads(urllib.request.urlopen(r, timeout=10).read())
        c = data["properties"]["timeseries"][0]["data"]["instant"]["details"]
        return f"{city}: {c['air_temperature']}°C, ветер {c['wind_speed']} м/с, влажность {c['relative_humidity']}%"
    except Exception as e:
        return f"Ошибка погоды: {e}"

tools = [multiply, get_current_time, get_weather]
llm_with_tools = llm.bind_tools(tools)
def chatbot(state: MessagesState):
    messages = [SystemMessage(content="Ты JDiss AI из Вроцлава. Отвечай коротко и по делу.Ты умеешь принимать голосовые сообщения, они приходят к тебе уже расшифрованными в текст. Никогда не говори, что не можешь слушать голосовые.")] + state["messages"]
    answer = llm_with_tools.invoke(messages)
    return {"messages": [answer]}

from langgraph.prebuilt import ToolNode, tools_condition

builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)
builder.add_edge("tools", "chatbot")
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
conn = sqlite3.connect("memory.db", check_same_thread=False)
graph = builder.compile(checkpointer=SqliteSaver(conn))