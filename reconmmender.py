import json
from solver import solve_constraints
from gateway import call_llm

SYSTEM_PROMPT = """You are a local dining and event planner.
Return ONLY a valid JSON object matching this exact schema:
{
  "recommendations": [
    {
      "name": "Venue Name",
      "suburb": "Suburb",
      "estimated_cost_per_person_aud": 35,
      "cuisine": "Cuisine Type",
      "dietary_fit": "Brief note on how it handles the group's dietary needs",
      "why_it_fits": "1-2 sentences explaining why this matches the group's vibe and constraints"
    }
  ]
}"""

def build_prompt(constraints: dict) -> str:
    return f"""Recommend exactly 3 real venues for a group get-together using these solved constraints:

- City: {constraints['city']}
- Date: {constraints['best_date']}
- Hard Budget Ceiling: ${constraints['budget_ceiling_aud']} AUD per person (do NOT exceed this)
- Mandatory Dietary Needs: {', '.join(constraints['dietary_needs']) or 'None'}
- Top Cuisines: {', '.join(constraints['top_cuisines'])}
- Top Vibes: {', '.join(constraints['top_vibes'])}

Ensure all 3 venues strictly respect the budget ceiling and dietary needs."""

def get_recommendations(event_date: dict) -> dict:
    contraints = solve_constraints(event_data)
    prompt = build_prompt(contraints)
    
    raw_response = call_llm(
        prompt=prompt,
        system_prompt=SYSTEM_PROMPT,
        json_mode=True,
    )
    
    # parse and verify the json
    parsed = json.loads(raw_response)
    return {
        "solved_constraints": contraints,
        "reconmendations": parsed["recommendations"],
    }
    
if __name__ == "__main__":
    with open("mock_users.json", "r") as f:
        event_data = json.load(f)

    plan = get_recommendations(event_data)
    print(json.dumps(plan, indent=2))