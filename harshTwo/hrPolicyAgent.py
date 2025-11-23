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
from langchain_openai import AzureChatOpenAI

import asyncio
import os
from dotenv import load_dotenv
load_dotenv()

#from asyncio import tools

#from harshTwo.hrPolicyServer import hr_policy_query_prompt

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
# tools = [DuckDuckGoSearchRun()]
# prompt = hub.pull("hwchase17/react")
# react_agent = create_react_agent(llm, tools, prompt)

async def run_hr_policy_agent(prompt: str) -> str:
    hr_mcp_server_path = os.path.abspath(
                            os.path.join(os.path.dirname(__file__), 
                                            "hrPolicyServer.py"))

    print("HR MCP server path: ", hr_mcp_server_path)
    server_params = StdioServerParameters(
        command="python",
        args=[hr_mcp_server_path],
    )
    
    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read, write) as session:
            print("initializing session")
            await session.initialize()
            
            print("\nloading tools & prompt")
            hr_policy_tools = await load_mcp_tools(session)
            hr_policy_prompt = await load_mcp_prompt(session,"hr_policy_query_prompt",arguments={"query": prompt})
            
            print("\nTools loaded :", hr_policy_tools[0].name)
            print("\nPrompt loaded :", hr_policy_prompt)
            
            print("\nCreating agent")
            # react_agent = create_react_agent(llm, hr_policy_tools, hr_policy_prompt)
            #react_agent = create_react_agent(llm, hr_policy_tools)
            # print("\nAnswering prompt : ", prompt)
            # agent_response = await react_agent.ainvoke(
            #     {"messages": hr_policy_prompt})

            # return agent_response["messages"][-1].content
            
            react_agent  = chat_agent_executor.create_react_agent(llm, hr_policy_tools)
            print("\nAnswering prompt : ", prompt)
            agent_response = await react_agent.ainvoke(
                {"messages": hr_policy_prompt})
            print("\nAgent response: ", agent_response["messages"][-1].content)
            return agent_response["messages"][-1].content
        
    return "Error"  



if __name__ == "__main__":
    # Run the HR policy agent with a sample query
    print("\nRunning HR Policy Agent...")
    response = asyncio.run(
        run_hr_policy_agent("What is the policy on remote work?"))

    print("\nResponse: ", response)  