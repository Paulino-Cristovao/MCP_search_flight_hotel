from typing import TypedDict, List, Annotated
import json
import operator
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, BaseMessage
from langgraph.graph import StateGraph, END
from backend.agents.flight_agent import flight_tool
from backend.agents.hotel_agent import hotel_tool
from backend.agents.transport_agent import transport_tool

# Load environment variables
load_dotenv()

class AgentState(TypedDict):
    request: dict
    flight_options: List[dict]
    hotel_options: List[dict]
    transport_options: List[dict]
    final_report: str
    logs: Annotated[List[str], operator.add]

# Initialize LLM
from langchain_community.llms import FakeListLLM

api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key == "your_key_here":
    print("WARNING: OPENAI_API_KEY not found. Using Fake LLM for testing.")
    llm = FakeListLLM(responses=[
        """# Travel Itinerary Report
        
        ## Flights
        - **Cheapest**: Mock Airways (€150)
        - **Fastest**: Agent Airlines (€200)
        
        ## Hotels
        - Grand Hotel (€120/night)
        - Budget Inn (€60/night)
        
        ## Transport
        - Train: Rail Europe (€50)
        - Bus: FlixBus (€20)
        
        **Total Estimated Cost**: €400 - €600
        """
    ])
else:
    llm = ChatOpenAI(model="gpt-4o", temperature=0.7)

# Node: Flight Search
async def flight_search_node(state: AgentState):
    request = state["request"]
    input_data = json.dumps({
        "origin": request["origin"],
        "destination": request["destinations"][0],
        "date": request["departureDate"]
    })
    
    result = await flight_tool.coroutine(input_data)
    try:
        flight_options = json.loads(result)
        return {
            "flight_options": flight_options,
            "logs": [f"Found {len(flight_options)} flight options."]
        }
    except Exception as e:
        return {
            "flight_options": [],
            "logs": [f"Error parsing flight results: {e}"]
        }

# Node: Hotel Search
async def hotel_search_node(state: AgentState):
    request = state["request"]
    input_data = json.dumps({
        "location": request["destinations"][0],
        "checkIn": request["departureDate"],
        "checkOut": request.get("returnDate", request["departureDate"])
    })
    
    result = await hotel_tool.coroutine(input_data)
    try:
        hotel_options = json.loads(result)
        return {
            "hotel_options": hotel_options,
            "logs": [f"Found {len(hotel_options)} hotel options."]
        }
    except Exception as e:
        return {
            "hotel_options": [],
            "logs": [f"Error parsing hotel results: {e}"]
        }

# Node: Transport Search
async def transport_search_node(state: AgentState):
    request = state["request"]
    input_data = json.dumps({
        "origin": request["origin"],
        "destination": request["destinations"][0],
        "date": request["departureDate"]
    })
    
    result = await transport_tool.coroutine(input_data)
    try:
        transport_options = json.loads(result)
        return {
            "transport_options": transport_options,
            "logs": [f"Found {len(transport_options)} transport options."]
        }
    except Exception as e:
        return {
            "transport_options": [],
            "logs": [f"Error parsing transport results: {e}"]
        }

# Node: Aggregator
async def aggregator_node(state: AgentState):
    from datetime import datetime
    
    request = state["request"]
    flight_options = state.get("flight_options", [])
    hotel_options = state.get("hotel_options", [])
    transport_options = state.get("transport_options", [])
    
    current_date = datetime.now().strftime("%B %d, %Y")
    
    prompt = f"""
    You are a Travel Supervisor Agent. Today's date is {current_date}.
    
    IMPORTANT: Use ONLY the research data provided below. Do not rely on your training data.
    The research agents have gathered CURRENT, REAL-TIME information as of {current_date}.
    
    Trip Request:
    - Origin: {request.get('origin')}
    - Destination: {', '.join(request.get('destinations', []))}
    - Departure Date: {request.get('departureDate')}
    - Return Date: {request.get('returnDate', 'One-way trip')}
    - Number of Travelers: {request.get('travelers')}
    
    Research Findings (CURRENT DATA as of {current_date}):
    
    Flights Found:
    {json.dumps(flight_options, indent=2)}
    
    Hotels Found:
    {json.dumps(hotel_options, indent=2)}
    
    Ground Transport Found:
    {json.dumps(transport_options, indent=2)}
    
    Task:
    Create a brief summary and cost comparison using the data above.
    - Highlight the cheapest options
    - Calculate total estimated cost
    - Keep it concise (3-4 sentences)
    - Format in plain text, not markdown
    
    Remember: This is CURRENT data from {current_date}, not historical data.
    """
    
    response = await llm.ainvoke([SystemMessage(content=prompt)])
    
    # Handle both FakeListLLM (returns string) and ChatOpenAI (returns object with .content)
    if isinstance(response, str):
        summary = response
    else:
        summary = response.content
    
    # Create structured report with both data and summary
    structured_report = {
        "summary": summary,
        "flights": flight_options,
        "hotels": hotel_options,
        "transport": transport_options,
        "metadata": {
            "origin": request.get('origin'),
            "destination": ', '.join(request.get('destinations', [])),
            "departureDate": request.get('departureDate'),
            "returnDate": request.get('returnDate'),
            "travelers": request.get('travelers'),
            "generatedAt": current_date
        }
    }
    
    return {
        "final_report": json.dumps(structured_report),
        "logs": ["Generated final report."]
    }

# Build Graph
def create_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("flight_search", flight_search_node)
    workflow.add_node("hotel_search", hotel_search_node)
    workflow.add_node("transport_search", transport_search_node)
    workflow.add_node("aggregator", aggregator_node)
    
    workflow.set_entry_point("flight_search")
    workflow.add_edge("flight_search", "hotel_search")
    workflow.add_edge("hotel_search", "transport_search")
    workflow.add_edge("transport_search", "aggregator")
    workflow.add_edge("aggregator", END)
    
    return workflow.compile()
