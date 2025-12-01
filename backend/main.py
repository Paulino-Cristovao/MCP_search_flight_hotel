from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sse_starlette.sse import EventSourceResponse
import json
import asyncio
from backend.agents.supervisor import create_graph
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="backend/templates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/debug", response_class=HTMLResponse)
async def debug_page(request: Request):
    return templates.TemplateResponse("debug.html", {"request": request})

@app.post("/research")
async def research(request: Request):
    data = await request.json()
    graph = create_graph()
    
    async def event_generator():
        try:
            async for event in graph.astream({"request": data, "logs": []}):
                for node, update in event.items():
                    if "logs" in update:
                        # Send the last log
                        last_log = update["logs"][-1]
                        yield {
                            "event": "message",
                            "data": json.dumps({"type": "log", "content": last_log})
                        }
                    
                    if "final_report" in update:
                        # final_report is already a JSON string from supervisor
                        yield {
                            "event": "message",
                            "data": json.dumps({"type": "report", "content": update["final_report"]})
                        }
        except Exception as e:
            print(f"Error in research: {e}")
            yield {
                "event": "message",
                "data": json.dumps({"type": "error", "content": str(e)})
            }

    return EventSourceResponse(event_generator())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
