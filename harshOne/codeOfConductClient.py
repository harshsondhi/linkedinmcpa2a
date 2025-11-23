from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.resources import load_mcp_resources
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import AIMessage

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

server_params = StdioServerParameters(
    command="python",
    args=[os.getcwd() + "/harshOne/codeOfConductServer.py"],
)


async def fetch_resource_content():
    print("Running MCP server...")
    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read, write) as session:
            print("Loading MCP resources...")
            await session.initialize()
            print("\nloading resources")
            resources = await load_mcp_resources(session)
            print(f"Loaded resources: {resources}")
            for resource in resources:
                print(f"\nFetching content from resource: {resource.metadata}")
            return resources[0].data
        
        
    return "done"    


if __name__ == "__main__":
    llm = ChatOpenAI(model="gpt-4o")
    print("\n-------------------------------------------------------")
    print("Running the code-of-client application")
    # Get content from the MCP resource
    retrieved_content = asyncio.run(fetch_resource_content())
    print("\nContent retrieved: ", retrieved_content)   
    
    user_query = "What are the data privacy policies of the company?"
    print("\nUser query: ", user_query)  
    
    _prompt = f"""Answer the query based on the following context provided.\n
                Context: {retrieved_content} \n
                query: {user_query}
                """
    prompt = ChatPromptTemplate.from_template( _prompt)
    chain = prompt | llm
    response = chain.invoke({"retrieved_content": retrieved_content, "user_query": user_query})
    print(response.content)
    

        

