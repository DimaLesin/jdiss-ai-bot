import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

llm = ChatOpenAI(
    model="openai/gpt-oss-20b",
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
        model_kwargs={"reasoning_effort": "low"},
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
        geo = json.loads(urllib.request.urlopen(f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=ru", timeout=10).read())
        place = geo["results"][0]
        url = f"https://api.open-meteo.com/v1/forecast?latitude={place['latitude']}&longitude={place['longitude']}&current=temperature_2m,apparent_temperature,wind_speed_10m"
        data = json.loads(urllib.request.urlopen(url, timeout=10).read())
        c = data["current"]
        return f"{place['name']}: {c['temperature_2m']}°C, ощущается как {c['apparent_temperature']}°C, ветер {c['wind_speed_10m']} км/ч"
    except Exception as e:
        return f"Ошибка погоды: {e}"

tools = [multiply, get_current_time, get_weather]
llm_with_tools = llm.bind_tools(tools)
def chatbot(state: MessagesState):
    messages = [SystemMessage(content="Ты JDiss AI из Вроцлава. Отвечай коротко и по делу.")] + state["messages"]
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