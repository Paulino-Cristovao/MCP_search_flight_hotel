from langchain_core.tools import Tool
from backend.tools.firecrawl import firecrawl_search
import json

async def search_flights(input_str: str) -> str:
    try:
        params = json.loads(input_str)
        origin = params.get("origin")
        destination = params.get("destination")
        date = params.get("date")
        
        print(f"Searching flights from {origin} to {destination} on {date} using Firecrawl...")

        query = f"flights from {origin} to {destination} on {date} cheap price booking"
        
        # Use Firecrawl to search - it returns structured data
        results = firecrawl_search.invoke(query)
        
        # Firecrawl returns JSON data directly
        return results

    except Exception as e:
        print(f"Error in flight search: {e}")
        return json.dumps([
            {"title": "Error occurred", "error": str(e)}
        ])

flight_tool = Tool(
    name="flight_search",
    func=None,
    coroutine=search_flights,
    description="Searches for flights between cities on specific dates using Firecrawl. Input should be a JSON string with origin, destination, and date."
)
