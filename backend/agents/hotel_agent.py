from langchain_core.tools import Tool
from backend.tools.firecrawl import firecrawl_search
import json

async def search_hotels(input_str: str) -> str:
    try:
        params = json.loads(input_str)
        location = params.get("location")
        check_in = params.get("checkIn")
        check_out = params.get("checkOut")
        
        print(f"Searching hotels in {location} from {check_in} to {check_out} using Firecrawl...")

        query = f"hotels in {location} {check_in} to {check_out} price booking"
        
        # Firecrawl returns structured data
        results = firecrawl_search.invoke(query)
        
        return results

    except Exception as e:
        print(f"Error in hotel search: {e}")
        return json.dumps([{"title": "Error occurred", "error": str(e)}])

hotel_tool = Tool(
    name="hotel_search",
    func=None,
    coroutine=search_hotels,
    description="Searches for hotels in a location for specific dates using Firecrawl. Input should be a JSON string with location, checkIn, and checkOut."
)
