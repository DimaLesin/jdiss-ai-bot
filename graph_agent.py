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
    try:        q = urllib.parse.quote(city)
        r = urllib.request.Request(f"https://wttr.in/{q}?format=j1", headers={"User-Agent": "curl/8"})
        data = json.loads(urllib.request.urlopen(r, timeout=10).read())
        c = data["current_condition"][0]
        return f"{city}: {c['temp_C']}°C, ощущается как {c['FeelsLikeC']}°C, ветер {c['windspeedKmph']} км/ч, {c['weatherDesc'][0]['value']}"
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