from langchain_core.tools import Tool
from backend.tools.firecrawl import firecrawl_search
import json

async def search_transport(input_str: str) -> str:
    try:
        params = json.loads(input_str)
        origin = params.get("origin")
        destination = params.get("destination")
        date = params.get("date")
        
        print(f"Searching transport from {origin} to {destination} on {date} using Firecrawl...")

        query = f"train bus from {origin} to {destination} {date} price booking"
        
        # Firecrawl returns structured data
        results = firecrawl_search.invoke(query)
        
        return results

    except Exception as e:
        print(f"Error in transport search: {e}")
        return json.dumps([{"title": "Error occurred", "error": str(e)}])

transport_tool = Tool(
    name="transport_search",
    func=None,
    coroutine=search_transport,
    description="Searches for ground transport (trains, buses) between cities using Firecrawl. Input should be a JSON string with origin, destination, and date."
)
