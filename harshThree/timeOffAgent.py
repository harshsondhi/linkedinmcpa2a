
import os
from langchain_openai import ChatOpenAI
#from langchain.agents import AgentExecutor, create_react_agent
from langchain_community.tools import DuckDuckGoSearchRun
#from langchain import hub
from langgraph.prebuilt import chat_agent_executor

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.prompts import load_mcp_prompt
from langgraph.prebuilt import create_react_agent


from mcp import ClientSession, StdioServerParameters
from mcp.client.streamable_http import streamablehttp_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.prompts import load_mcp_prompt

from langgraph.prebuilt import create_react_agent

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

async def run_timeoff_agent(user: str, prompt: str,) -> str:
    mcp_server_url="http://localhost:8000"
    
    try:
        async with streamablehttp_client(mcp_server_url) as (read, write,_):
            async with ClientSession(read, write) as session:
                print("initializing session")
                await session.initialize()
                
                print("\nloading tools & prompt")
                timeoff_tools = await load_mcp_tools(session)
                timeoff_prompt = await load_mcp_prompt(
                    session,
                    "timeoff_llm_prompt",
                    arguments={"user": user, "prompt": prompt}
                )
                
                for tool in timeoff_tools:
                    print("Tool : ", tool.name, " - ", tool.description)
                    
                print("\nPrompt loaded :", timeoff_prompt)  
                
                react_agent  = chat_agent_executor.create_react_agent(llm, timeoff_tools)
                print("\nAnswering prompt : ", prompt)
                agent_response = await react_agent.ainvoke(
                    {"messages": timeoff_prompt})
                print("\nAgent response: ", agent_response["messages"][-1].content)
                return agent_response["messages"][-1].content  
                
    except Exception as e:
        print(f"Error: {e}")
        return "Error"
        
if __name__ == "__main__":
    #
    response = asyncio.run(
        run_timeoff_agent("Alice", 
                    "What is my time off balance?"))
    print("\nResponse: ", response)

    response = asyncio.run(
        run_timeoff_agent("Alice", 
                    "File a time off request for 5 days starting from 2025-05-05"))
    print("\nResponse: ", response)

    response = asyncio.run(
        run_timeoff_agent("Alice", 
                    "What is my time off balance now?"))
    print("\nResponse: ", response)



