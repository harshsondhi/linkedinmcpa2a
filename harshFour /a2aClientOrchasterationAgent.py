from a2a.client import A2AClient
from typing import Any
import httpx
from uuid import uuid4
from a2a.types import(
    SendMessageRequest,
    SendMessageResponse,
    MessageSendParams,
    SendStreamingMessageRequest
)

from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage,AnyMessage
import operator
import asyncio
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import uuid
import json
load_dotenv()

model = ChatOpenAI(model="gpt-4o-mini", temperature=0)



async def execute_a2a_agent(
       agent_card_url: str,
       user: str,
       prompt: str
    ) -> str:
    
    
    print("Retrieving agent card at ", agent_card_url)    
    async with httpx.AsyncClient(timeout=30) as httpx_client:
        a2a_client = await A2AClient.get_client_from_agent_card_url(httpx_client, agent_card_url)
        print("Agent url received:", a2a_client.url)
        
        input_dict = {"user": user, "prompt": prompt}
        
        send_message_payload: dict[str, Any] = {
            "message": {
                "role": "user",
                "parts": [
                    {"kind": "text", "text": json.dumps(input_dict)},
                ],
                "messageId": uuid4().hex,
            },
        }
        
        print("prompting agent ", client.url)
        request = SendMessageRequest(
            id=str(uuid4()),
            params=MessageSendParams(**send_message_payload)
        )
        response = await a2a_client.send_message(request)
        
        response_json = response.model_dump(mode = "json", exclude_none=True)
        
        text = response_json.get("result").get("parts")[0].get("text")
        print("Response from agent = ", text)
        return text
    
    
    
    class RouterAgentState(TypedDict):
        messages: Annotated[list[AnyMessage], operator.add]
        
        
    class RouterHRAgent:
        
        def __init__(self, model,system_prompt, user, debug=False):
            self.model = model
            self.system_prompt = system_prompt
            self.user = user
            self.debug = debug  
            
            router_graph = StateGraph(RouterAgentState )  
            
            router_graph.add_node("Router", self.call_llm)
            router_graph.add_node("Policy_Agent", self.policy_agent_node)
            router_graph.add_node("Timeoff_Agent", self.timeoff_agent_node)
            router_graph.add_node("Unsupported_functions", self.unsupported_node)
            
            router_graph.add_conditional_edges(
                "Router",
                self.find_route,
                {"POLICY": "Policy_Agent",
                "TIMEOFF": "Timeoff_Agent",
                "UNSUPPORTED": "Unsupported_functions"}
            )
            
            router_graph.add_edge("Policy_Agent", END)
        router_graph.add_edge("Timeoff_Agent", END)
        router_graph.add_edge("Unsupported_functions", END)

        # Set where there graph starts
        router_graph.set_entry_point("Router")
        self.router_graph = router_graph.compile()
        
        
        
    def call_llm(self, state: RouterAgentState) -> RouterAgentState:
        messages = state["messages"]

        if self.debug:
            print(f"Call LLM received {messages}")

        # If system prompt exists, add to messages in the front
        if self.system_prompt:
            messages = [SystemMessage(content=self.system_prompt)] + messages

        # invoke the model with the message history
        result = self.model.invoke(messages)

        if self.debug:
            print(f"Call LLM result {result}")
        return {"messages": [result]}
    
    def policy_agent_node(self, state: RouterAgentState) -> RouterAgentState:
        messages = state["messages"]
        user_message = messages[0]
        prompt = user_message.content
        print(f"Policy agent node received {prompt}")
        
        response = asyncio.run(
            execute_a2a_agent(
                "http://localhost:9001/",
                self.user,
                prompt
            ))
        
        if self.debug:
            print(f"Policy agent response {response}")
            
        return {"messages": [AIMessage(content=response)]}   
    
    
    
    def timeoff_agent_node(self, state: RouterAgentState) -> RouterAgentState:
        messages = state["messages"]
        user_message = messages[0]
        prompt = user_message.content
        print(f"Timeoff agent node received {prompt}")
        
        response = asyncio.run(
            execute_a2a_agent(
                "http://localhost:9002/",
                self.user,
                prompt
            ))
        
        if self.debug:
            print(f"Timeoff agent response {response}")
            
        return {"messages": [AIMessage(content=response)]} 
    
    
    def unsupported_node(self, state: RouterAgentState) -> RouterAgentState:
        messages = state["messages"]
        print(f"Unsupported node invoked")
        
        response = """Sorry, I cannot help you with this request.
        I only support HR policy queries and timeoff requests.
        Please contact your HR representative for assistance."""
        
        if self.debug:
            print(f"Unsupported node response {response}")
            
        return {"messages": [AIMessage(content=response)]}
    
    
    def find_route(self, state: RouterAgentState):
        last_message = state["messages"][-1]
        if self.debug:
            print("Router: Last result from LLM : ", last_message)

        # Set the last message as the destination
        destination = last_message.content

        print(f"Destination chosen : {destination}")
        return destination
    
    
    
    if __name__ == "__main__":
        try:    
            user = "Harsh"
            
            system_prompt = """ 
            You are a Router, that analyzes the input query and chooses 3 options:
            POLICY: If the query is about HR policies, like leave, remote work, etc.
            TIMEOFF: If the query is about time off requests, both creating requests and checking balances
            UNSUPPORTED: Any other query that is not related to HR policies or time off requests.
        
            The output should only be just one word out of the possible 3 : POLICY, TIMEOFF, UNSUPPORTED.
            """
            
            router_agent = RouterHRAgent(
                model,
                system_prompt,
                user,
                debug=False
            )
            
            user_inputs = [
                "Tell me about payroll processing",
                "What is the policy for remote work?",
                "What is my vacation balance?",
                "File a time off request for 5 days starting from 2025-05-05",
                "What is vacation balance now?",
            ]
            
            config = {"configurable": {"thread_id": str(uuid.uuid4())}}
            
            for input in user_inputs:
                print("\n\n========================")
                print("User input: ", input)
                user_message = {"messages": [HumanMessage(input)]}
                ai_response = router_agent.router_graph.invoke(user_message, config=config)
                
                final_message = final_state["messages"][-1]
                print(f"\nAGENT : {ai_response['messages'][-1].content}")
                
        except Exception as e:
            print(f"Error in Router HR Agent: {e}")        
            
        