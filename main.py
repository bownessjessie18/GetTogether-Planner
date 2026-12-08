from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from db import supabase
from voter import borda_count

app = FastAPI(title="GetTogether Planner API")

# create what the frontend sends

class EventCreate(BaseModel):
    title: str
    city: str = "Brisbane"
    candidate_dates: list[str]
    
class SurveySubmit(BaseModel):
    name: str
    available_dates: list[str]
    max_budget_aud: int
    dietary_needs: list[str] = []
    preferred_cuisines: list[str] = []
    preferred_vibes: list[str] = []
    
class VoteSubmit(BaseModel):
    participant_id: str
    ranked_venue_ids: list[str]
    
    
# Create an event
@app.post("/events")
def create_event(payload: EventCreate):
    res = supabase.table("events").insert(payload.model_dump()).execute()
    return res.data[0]

@app.post("/events/{event_id}/responses")
def submit_survey(event_id: str, payload: SurveySubmit):
    #create a participant first
    p_res = supabase.table("participants").insert({
        "event_id": event_id,
        "name": payload.name,
    }).execute()
    participant_id = p_res.data[0]["id"]
    #save the survey response
    r_res = supabase.table("responses").insert({
        "event_id": event_id,
        "participant_id": participant_id,
        "available_dates": payload.available_dates,
        "max_budget_aud": payload.max_budget_aud,
        "dietary_needs": payload.dietary_needs,
        "preferred_cuisines": payload.preferred_cuisines,
        "preferred_vibes": payload.preferred_vibes,
    }).execute()
    return {
        "participant_id": participant_id, "response": r_res.data[0]
    }
    
    # --- 3. Generate Recommendations ---
@app.post("/events/{event_id}/recommendations")
def generate_recommendations(event_id: str):
    responses = supabase.table("responses").select("*").eq("event_id", event_id).execute().data
    if not responses:
        raise HTTPException(status_code=400, detail="No survey responses yet")

    # Find group's lowest max budget
    budget_ceiling = min(r["max_budget_aud"] for r in responses)

    # Mock recs for now so you can test the full loop fast
    # (We'll plug in your maps_recommender.py right after this works!)
    recs_to_save = [
        {
            "event_id": event_id,
            "name": "Julius Pizzeria",
            "suburb": "South Brisbane",
            "estimated_cost_aud": min(45, budget_ceiling),
            "maps_url": "https://maps.google.com/?q=Julius+Pizzeria+Brisbane",
            "why_it_fits": "Great for groups, fits budget.",
        },
        {
            "event_id": event_id,
            "name": "Happy Boy",
            "suburb": "Fortitude Valley",
            "estimated_cost_aud": min(40, budget_ceiling),
            "maps_url": "https://maps.google.com/?q=Happy+Boy+Brisbane",
            "why_it_fits": "Lively vibe, easy to share dishes.",
        },
    ]

    saved = supabase.table("recommendations").insert(recs_to_save).execute().data
    return {"budget_ceiling_aud": budget_ceiling, "recommendations": saved}


# --- 4. Submit Vote & Tally Results ---
@app.post("/events/{event_id}/votes")
def submit_vote(event_id: str, payload: VoteSubmit):
    supabase.table("votes").insert({
        "event_id": event_id,
        "participant_id": payload.participant_id,
        "ranked_venue_ids": payload.ranked_venue_ids,
    }).execute()

    # Fetch all votes for this event and run Borda Count
    all_votes = supabase.table("votes").select("ranked_venue_ids").eq("event_id", event_id).execute().data
    ballots = [v["ranked_venue_ids"] for v in all_votes]
    tally = borda_count(ballots)
    return tally

@app.get("/")
def serve_create_event():
    return FileResponse("templates/create_event.html")

@app.get("/events/{event_id}")
def get_event(event_id: str):
    res = supabase.table("events").select("*").eq("id", event_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Event not found")
    return res.data[0]

@app.get("/survey/{event_id}")
def survey_page(event_id: str):
    return FileResponse("templates/survey.html")

# get the recomendations stored in the database
@app.get("/events/{event_id}/recommendations")
def get_recommendations(event_id: str):
    res = supabase.table("recommendations").select("*").eq("event_id", event_id).execute()
    return res.data or []

@app.get("/vote/{event_id}")
def serve_vote_page(event_id: str):
    return FileResponse("templates/vote.html")