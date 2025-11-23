import os
from dotenv import load_dotenv
from fastmcp import FastMCP

from timeOffDatastore import TimeOffDatastore


load_dotenv()
timeoff_mcp = FastMCP("TimeOff-MCP-Server")
timeoff_db = TimeOffDatastore()


@timeoff_mcp.tool()
def get_timeoff_balance(employee_name: str) -> str:
    """Get timeoff balance for a specific employee."""
    print("Getting timeoff balance for employee: ", employee_name)
    balance = timeoff_db.get_timeoff_balance(employee_name)
    if balance is not None:
        return f"{employee_name} has {balance} days of timeoff remaining."
    else:
        return f"Employee {employee_name} not found."
    
    
@timeoff_mcp.tool()
def request_timeoff(employee_name: str, start_day: str, total_days: int) -> str:
    """Add a timeoff request for an employee."""
    print("Requesting timeoff for employee: ", employee_name)
    try:
        result = timeoff_db.add_timeoff_request(employee_name, start_day, total_days)
        return result
    except ValueError as e:
        return str(e)    
    
    
    
@timeoff_mcp.prompt()
def timeoff_llm_prompt(user: str, prompt: str) -> str:  
    """Generates a a prompt for the LLM to use to answer the query
    give a user and a query"""
    print("Generating prompt for user: ", user)
    return f"""
    You are a helpful timeoff assistant. 
    Execute the action requested in the query using the tools provided to you.
    Action: {prompt}
    The tasks need to be executed in terms of the user {user}
    
    """
    
    
if __name__ == "__main__":   
    timeoff_mcp.run(transport="streamable-http",
                    host="localhost",
                    port=8000,
                    path="/",
                    log_level="debug")   