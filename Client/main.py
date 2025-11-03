import asyncio
from typing import TypedDict, Annotated, List, Union
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage

# MCP imports
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from dotenv import load_dotenv
load_dotenv()
# 1. Define Graph State (The communication history)
class AgentState(TypedDict):
    """
    Represents the state of our graph.
    Messages: A list of messages (history) passed between nodes.
    """
    messages: Annotated[List[BaseMessage], lambda x, y: x + y]

# Server configuration
SERVER_CONFIG = {
    "math_server": {
        "url": "http://localhost:8000/mcp",
        "transport": "streamable_http",
    }
}


# 2. Define the Core Nodes

# Node 1: Call the LLM (The brain)
async def call_model(state: AgentState) -> dict:
    """
    Invokes the LLM to get a response or a tool call decision.
    """
    messages = state["messages"]
    
    # The model is bound with the tools globally
    response = await llm_with_tools.ainvoke(messages)
    
    return {"messages": [response]}


# 3. Define the Edge Logic (The decision maker)

def should_continue(state: AgentState) -> str:
    """
    Determines whether the graph should continue to execute tools or end.
    """
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    
    return END


# 4. Agent Initialization and Graph Building

async def build_and_run_graph():
    
    # Initialize the MultiServerMCPClient
    client = MultiServerMCPClient(SERVER_CONFIG)
    
    # Load tools asynchronously
    tools = await client.get_tools()
    print(f"✅ Loaded Tools: {[t.name for t in tools]}")

    # Initialize the LLM and bind the MCP tools to it
    global llm_with_tools
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    llm_with_tools = llm.bind_tools(tools)
    
    # Create the ToolNode (handles execution of all tools)
    tool_node = ToolNode(tools)

    # Build the StateGraph
    graph_builder = StateGraph(AgentState)
    
    # Add nodes
    graph_builder.add_node("call_model", call_model)
    graph_builder.add_node("tools", tool_node)
    
    # Define the initial entry point
    graph_builder.add_edge(START, "call_model")
    
    # Define the conditional edge from 'call_model'
    # The condition function 'should_continue' decides the next node
    graph_builder.add_conditional_edges(
        "call_model",
        should_continue,
        {
            "tools": "tools",  # If LLM wants a tool, go to 'tools' node
            END: END           # If LLM has the final answer, end
        }
    )
    
    # Define the edge from 'tools' node
    # After tool execution, always loop back to the 'call_model' node 
    # so the LLM can see the result (ToolMessage) and generate a final answer.
    graph_builder.add_edge("tools", "call_model")
    
    # Compile the graph
    return graph_builder.compile()
async def call_agent(initial_state):
    global agent
    return agent.ainvoke(initial_state)
agent = asyncio.run(build_and_run_graph())

# Run the function
if __name__ == "__main__":
    # query = "What is 123 multiplied by 4, and then what is the result of that divided by 3?"
    # asyncio.run(build_and_run_graph(query))
    while(True):
        user_query= input("Enter Your Query:")
        print(f"Human Message:{user_query}")
        if user_query == "exit" or user_query == "q":
            print("Thank you for using the agent")
            break
        initial_state = AgentState(messages=[HumanMessage(content=user_query)])
        final_state = asyncio.run(agent.ainvoke(initial_state)) 
        final_message = final_state["messages"][-1].content
        print(f"Agent Response:{final_message}")