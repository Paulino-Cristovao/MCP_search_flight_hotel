# ✈️ Travel Itinerary Cost Analyzer

Instant, real-time travel search that shows you actual prices and real booking links — no mock data, no outdated feeds.

Just type where you're going and when. In seconds you get:

- **Live flight prices** pulled straight from Google Flights, Skyscanner, and Kayak  
- **Real hotel rates** and availability from Google Hotels, Booking.com, and Expedia  
- **Ground transport options** (trains, buses, rides) with current schedules and prices  
- **Direct booking links** you can click and reserve immediately  
- **Smart total-cost breakdown** and money-saving recommendations  

Powered purely by **Firecrawl** (live web scraping) + **GPT-4o** (extraction & reasoning). No travel APIs, no affiliate partnerships, no middlemen.

Beautiful glassmorphism interface with live progress updates, Google-style result cards, and smooth animations.

**One-click setup.** Just add your Firecrawl and OpenAI keys and go.

The fastest, most accurate, and cheapest way in 2025 to see what a trip will actually cost — before you book anything.

**Real prices. Real links. Real simple.**

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API Key (required for real data extraction)
- Firecrawl API Key (required for web scraping)

### Installation

1. **Clone the repository**
```bash
cd MCP_search_flight_hotel
```

2. **Configure environment variables**
```bash
echo "OPENAI_API_KEY=your_openai_key" > .env
echo "FIRECRAWL_API_KEY=your_firecrawl_key" >> .env
```

3. **Run the application**
```bash
chmod +x run.sh
./run.sh
```

4. **Open your browser**
```
http://localhost:8000
```

## 📁 Project Structure

```
MCP_search_flight_hotel/
├── backend/
│   ├── agents/           # AI agent implementations
│   │   ├── flight_agent.py    # Uses GPT-4o-mini to extract flight data
│   │   ├── hotel_agent.py     # Extracts hotel info with booking links
│   │   ├── transport_agent.py # Parses train/bus options
│   │   └── supervisor.py      # Aggregates and structures results
│   ├── tools/            # Utility tools
│   │   └── firecrawl.py       # Web scraping with Firecrawl
│   ├── templates/        # Jinja2 HTML templates
│   │   └── index.html         # Main UI with card layouts
│   ├── static/           # CSS & JavaScript
│   │   ├── css/
│   │   │   └── style.css      # Card styling and animations
│   │   └── js/
│   │       └── app.js         # SSE handling and card rendering
│   ├── main.py           # FastAPI application
│   └── requirements.txt
├── .venv/                # Virtual environment
├── .env                  # Environment variables (create this)
├── .gitignore
└── run.sh                # Startup script
```

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML5, Vanilla JavaScript, Tailwind CSS
- **AI Framework**: LangGraph (orchestration)
- **LLM**: GPT-4o (supervisor summaries and cost comparison)
- **Web Scraping**: Firecrawl API (structured data extraction)
- **Templating**: Jinja2
- **Real-time Updates**: Server-Sent Events (SSE)

## 🎯 How It Works

1. **User Input**: User enters trip details (origin, destination, dates, travelers)

2. **Parallel Agent Research**:
   - **Flight Agent**: 
     - Searches web via Firecrawl for "flights from X to Y on DATE"
     - Firecrawl extracts structured data (airline, price, times, booking links)
   - **Hotel Agent**: 
     - Searches for hotels via Firecrawl
     - Gets hotel names, prices, ratings, and booking URLs
   - **Transport Agent**: 
     - Searches for trains/buses via Firecrawl
     - Extracts provider info, schedules, and booking links

3. **Firecrawl Data Extraction**:
   - Firecrawl searches and scrapes travel websites
   - Returns structured JSON with prices, times, and real booking links
   - Falls back to mock data if API key not configured

4. **Supervised Aggregation**:
   - Supervisor Agent receives all structured data from Firecrawl
   - GPT-4o generates cost comparison summary
   - Returns JSON with summary + structured cards data

5. **Beautiful UI Display**:
   - Frontend renders results as interactive cards
   - Each card shows prices, times, and booking links
   - Google Flights/Hotels-style layout
   - Real-time streaming via SSE

## 🔑 API Keys

### OpenAI
Get your API key from: https://platform.openai.com/api-keys

### Firecrawl
Get your API key from: https://firecrawl.dev

**Note**: The app will work with mock data if API keys are not provided, useful for testing.

## 📝 License

MIT

## 🤝 Contributing

Contributions welcome! Feel free to open issues or submit pull requests.
