from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
from dotenv import load_dotenv
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite"
)
# ****************** TOOLS **********************

client = MultiServerMCPClient(
    {
        "arith": {
            "transport": "stdio",
            "command": r"D:\Agentic AI\venv\Scripts\python.exe",
            "args": [
                "-u",
                r"D:\Agentic AI\mcp_server.py"
            ],
        },
        "expense": {
            "transport": "streamable_http", 
            "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
        }
    }
)



class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

    
async def build_graph():
    
    tools = await client.get_tools()

    print(tools)
    
    llm_with_tools = llm.bind_tools(tools)


    async def chat_node(state: ChatState):
        
        messages = state['messages']
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}
        
    #  this ToolNode is already async in nature
    tool_node = ToolNode(tools)

    graph = StateGraph(ChatState)

    graph.add_node('chat_node', chat_node)
    graph.add_node('tools', tool_node)

    graph.add_edge(START, 'chat_node')
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge('tools', 'chat_node')

    chatbot = graph.compile()
    return chatbot
    
async def main():
    
    chatbot = await build_graph()
    
    result = await chatbot.ainvoke({"messages": [HumanMessage(content = "Add an expense - Rs 500 on Udemy course on 20 June 2026")]})
    
    print(result['messages'][-1].content[0]['text'])

if __name__ == '__main__':
    asyncio.run(main())  