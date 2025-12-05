from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import csv
import os
import re

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Resolve path relative to this file (backend/main.py) -> parent dir -> homeowner_leads.csv
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEADS_FILE = os.path.join(BASE_DIR, "..", "homeowner_leads.csv")


class ChatRequest(BaseModel):
    message: str

def load_leads():
    leads = []
    if os.path.exists(LEADS_FILE):
        with open(LEADS_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                leads.append(row)
    return leads

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Landscaping Chatbot API is running"}

@app.post("/chat")
def chat(request: ChatRequest):
    message = request.message.lower()
    all_leads = load_leads()
    found_leads = []

    # Simple keyword extraction/intent matching
    
    # Location filtering
    # Extract potential location/city names is hard without NLP, 
    # but we can check if any known location exists in the query.
    # For simplicity: check if words in query match Filtering Logic column or Location column.
    
    keywords = message.split()
    
    for lead in all_leads:
        match_score = 0
        lead_str = (lead.get("Title", "") + " " + lead.get("Location", "") + " " + lead.get("Type", "")).lower()
        
        # Exact word matches
        for word in keywords:
            if word in lead_str and len(word) > 3: # Ignore small words
                match_score += 1
                
        # "All leads" or "show me leads" fallback
        if "show" in message or "list" in message or "leads" in message:
             # If just generic query, return top ones
             match_score += 0.1 

        if match_score > 0:
            # Attach score for sorting
            lead['_temp_score'] = match_score
            found_leads.append(lead)

    # Sort by relevance
    found_leads.sort(key=lambda x: x.get('_temp_score', 0), reverse=True)
    
    # Format response
    top_leads = found_leads[:5]
    
    if not top_leads:
        return {
            "response": "I couldn't find any specific homeowner leads matching that. Try asking for a location like 'Boca Raton' or 'Miami'.",
            "leads": []
        }

    response_text = f"I found {len(found_leads)} leads that might interest you. Here are the top {len(top_leads)}:"
    
    return {
        "response": response_text,
        "leads": top_leads
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
