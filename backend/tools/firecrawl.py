from langchain_core.tools import tool
from firecrawl import FirecrawlApp
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@tool
def firecrawl_search(query: str):
    """
    Scrapes live travel data from MULTIPLE sources using Firecrawl:
    - Flights: Google Flights, Skyscanner, Kayak
    - Hotels: Google Hotels, Booking.com  
    - Transport: Rome2Rio, Trainline
    
    Returns combined results from all sources with GPT-4o extraction.
    """
    api_key = os.getenv("FIRECRAWL_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key or api_key == "your_key_here":
        return json.dumps([{"error": "FIRECRAWL_API_KEY required for real data"}])
    
    if not openai_key or openai_key == "your_key_here":
        return json.dumps([{"error": "OPENAI_API_KEY required for data extraction"}])
    
    app = FirecrawlApp(api_key=api_key)
    
    try:
        # Determine category and build URLs for multiple sources
        urls_to_scrape = []
        
        if "flight" in query.lower():
            # Parse query: "flights from Paris to Porto on 2025-12-31"
            parts = query.lower().replace("flights", "").replace("from", "").replace("to", "|").replace("on", "|").strip()
            try:
                origin, destination, date = [p.strip() for p in parts.split("|")]
                
                # Multiple flight sources
                urls_to_scrape = [
                    {
                        "url": f"https://www.google.com/travel/flights/search?q=flights+from+{origin.replace(' ', '+')}+to+{destination.replace(' ', '+')}&date={date}",
                        "source": "Google Flights"
                    },
                    {
                        "url": f"https://www.skyscanner.com/transport/flights/{origin.lower()}/{destination.lower()}/{date.replace('-', '')}",
                        "source": "Skyscanner"
                    },
                    {
                        "url": f"https://www.kayak.com/flights/{origin.upper()}-{destination.upper()}/{date}",
                        "source": "Kayak"
                    }
                ]
            except:
                # Fallback to generic search
                urls_to_scrape = [
                    {"url": f"https://www.google.com/travel/flights?q={query.replace(' ', '+')}", "source": "Google Flights"}
                ]
                
        elif "hotel" in query.lower():
            # Parse: "hotels in Porto from 2025-12-31 to 2026-01-08"
            location = query.split("in")[-1].split("from")[0].strip()
            
            urls_to_scrape = [
                {
                    "url": f"https://www.google.com/travel/hotels/{location.replace(' ', '%20')}",
                    "source": "Google Hotels"
                },
                {
                    "url": f"https://www.booking.com/searchresults.html?ss={location.replace(' ', '+')}",
                    "source": "Booking.com"
                }
            ]
            
        else:  # transport
            urls_to_scrape = [
                {
                    "url": f"https://www.rome2rio.com/map/{query.replace(' ', '-')}",
                    "source": "Rome2Rio"
                }
            ]
        
        # Scrape all sources
        print(f"🔍 Scraping {len(urls_to_scrape)} sources for: {query}")
        all_scraped_content = []
        
        for source_info in urls_to_scrape:
            url = source_info["url"]
            source_name = source_info["source"]
            
            try:
                print(f"  📡 Scraping {source_name}: {url}")
                scrape_result = app.scrape(url, formats=['markdown'])
                
                markdown_content = ""
                if hasattr(scrape_result, 'markdown'):
                    markdown_content = scrape_result.markdown
                elif isinstance(scrape_result, dict) and 'markdown' in scrape_result:
                    markdown_content = scrape_result['markdown']
                
                if markdown_content:
                    all_scraped_content.append({
                        "source": source_name,
                        "url": url,
                        "content": markdown_content[:8000]  # Limit to avoid token overflow
                    })
                    print(f"  ✅ {source_name}: {len(markdown_content)} chars")
                else:
                    print(f"  ⚠️  {source_name}: No content")
                    
            except Exception as e:
                print(f"  ❌ {source_name} failed: {e}")
                continue
        
        if not all_scraped_content:
            print("❌ No content scraped from any source")
            return json.dumps([])
        
        # Combine all content for GPT-4o extraction
        print(f"🤖 Extracting structured data from {len(all_scraped_content)} sources with GPT-4o...")
        
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import SystemMessage
        
        llm = ChatOpenAI(model="gpt-4o", temperature=0)
        
        # Build combined extraction prompt
        combined_content = "\n\n---\n\n".join([
            f"SOURCE: {item['source']}\nURL: {item['url']}\nCONTENT:\n{item['content']}"
            for item in all_scraped_content
        ])
        
        # Create extraction prompt based on type
        if "flight" in query.lower():
            extraction_prompt = f"""Extract ALL flight options from these multiple travel websites.

{combined_content}

Return a JSON array of flights with this EXACT structure:
[
  {{
    "airline": "airline name",
    "price": 123,
    "currency": "EUR" or "USD",
    "departureTime": "8:20 PM",
    "arrivalTime": "9:30 PM",
    "duration": "2h 10min",
    "stops": "Nonstop" or "1 stop",
    "route": "CDG-OPO",
    "source": "Google Flights" or "Skyscanner" or "Kayak",
    "bookingLink": "actual URL from that source"
  }}
]

CRITICAL:
- Extract REAL prices, times, airlines from ALL sources
- Include the source name for each flight
- Include the booking URL specific to that source
- Combine results from all sources
- Sort by price (cheapest first)
- Return top 10 cheapest options
- Return ONLY valid JSON array, no explanation
- If no flights found, return []
"""

        elif "hotel" in query.lower():
            extraction_prompt = f"""Extract ALL hotel options from these multiple travel websites.

{combined_content}

Return a JSON array of hotels with this EXACT structure:
[
  {{
    "name": "hotel name",
    "price": 120,
    "currency": "EUR" or "USD",
    "rating": 4.5,
    "location": "area/neighborhood",
    "source": "Google Hotels" or "Booking.com",
    "bookingLink": "actual URL from that source"
  }}
]

CRITICAL:
- Extract REAL hotel names, prices, ratings from ALL sources
- Include the source name for each hotel  
- Include booking URL specific to that source
- Combine results from all sources
- Sort by price (cheapest first)
- Return top 10 cheapest options
- Return ONLY valid JSON array, no explanation
- If no hotels found, return []
"""

        else:  # transport
            extraction_prompt = f"""Extract ALL transport options from these travel websites.

{combined_content}

Return a JSON array with this EXACT structure:
[
  {{
    "type": "train" or "bus",
    "provider": "company name",
    "price": 50,
    "currency": "EUR" or "USD",
    "departureTime": "09:00",
    "arrivalTime": "13:00",
    "duration": "4h",
    "source": "Rome2Rio" or "Trainline",
    "bookingLink": "actual URL from that source"
  }}
]

CRITICAL:
- Extract REAL transport options, prices, times from ALL sources
- Include the source name
- Include booking URL
- Combine results from all sources
- Sort by price (cheapest first)
- Return top 10 cheapest options
- Return ONLY valid JSON array, no explanation
- If no options found, return []
"""

        # Extract structured data with LLM
        response = llm.invoke([SystemMessage(content=extraction_prompt)])
        extracted_json = response.content.strip()
        
        # Remove markdown code blocks if present
        if extracted_json.startswith("```"):
            extracted_json = extracted_json.split("```")[1]
            if extracted_json.startswith("json"):
                extracted_json = extracted_json[4:]
            extracted_json = extracted_json.strip()
        
        # Parse and validate
        try:
            structured_data = json.loads(extracted_json)
            if isinstance(structured_data, list):
                print(f"✅ Extracted {len(structured_data)} total options from all sources")
                print(f"📊 Sources covered: {', '.join([item['source'] for item in all_scraped_content])}")
                return json.dumps(structured_data)
            else:
                print(f"⚠️  Unexpected format: {type(structured_data)}")
                return json.dumps([])
        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error: {e}")
            print(f"LLM response: {extracted_json[:500]}")
            return json.dumps([])
        
    except Exception as e:
        print(f"❌ Firecrawl multi-source error: {e}")
        import traceback
        traceback.print_exc()
        return json.dumps([{"error": str(e)}])
        
    except Exception as e:
        print(f"Firecrawl error: {e}")
        # Return mock data on error
        if "flight" in query.lower():
            return json.dumps([
                {"airline": "Ryanair", "price": 65, "currency": "EUR", "departureTime": "8:20 PM", "arrivalTime": "9:30 PM", "duration": "2h 10min", "stops": "Nonstop", "bookingLink": "https://www.google.com/flights"},
                {"airline": "easyJet", "price": 114, "currency": "EUR", "departureTime": "9:25 PM", "arrivalTime": "10:40 PM", "duration": "2h 15min", "stops": "Nonstop", "bookingLink": "https://www.google.com/flights"}
            ])
        elif "hotel" in query.lower():
            return json.dumps([
                {"name": "Grand Hotel", "price": 120, "currency": "EUR", "rating": 4.5, "location": "City Center", "bookingLink": "https://www.booking.com"},
                {"name": "Budget Inn", "price": 60, "currency": "EUR", "rating": 3.2, "location": "Downtown", "bookingLink": "https://www.booking.com"}
            ])
        else:
            return json.dumps([
                {"type": "train", "provider": "Rail Europe", "price": 50, "currency": "EUR", "duration": "4h", "bookingLink": "https://www.trainline.eu"},
                {"type": "bus", "provider": "FlixBus", "price": 20, "currency": "EUR", "duration": "6h", "bookingLink": "https://www.flixbus.com"}
            ])

@tool
def firecrawl_scrape(url: str):
    """
    Scrapes a specific URL using Firecrawl.
    """
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return "Error: FIRECRAWL_API_KEY not found in environment variables."
    
    app = FirecrawlApp(api_key=api_key)
    
    try:
        result = app.scrape(url, formats=['markdown', 'html'])
        return json.dumps(result)
    except Exception as e:
        return f"Error scraping with Firecrawl: {e}"
