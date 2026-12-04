import json
from dotenv import load_dotenv
from google import genai
from solver import solve_constraints

load_dotenv()

# Automatically uses GEMINI_API_KEY from your .env file
client = genai.Client()


def get_grounded_recommendations(event_data: dict):
    constraints = solve_constraints(event_data)

    prompt = f"""Recommend exactly 3 real restaurants in {constraints['city']} for a group dinner on {constraints['best_date']}.

Hard constraints:
- Maximum budget: ${constraints['budget_ceiling_aud']} AUD per person
- Must accommodate these dietary needs: {', '.join(constraints['dietary_needs']) or 'None'}

Group preferences:
- Top cuisines: {', '.join(constraints['top_cuisines'])}
- Top vibes: {', '.join(constraints['top_vibes'])}

For each venue, include the suburb, estimated cost per person, and why it fits the group."""

    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        tools=[
            {
                "type": "google_search",
                # "latitude": -27.4698,
                # "longitude": 153.0251,
            }
        ],
    )

    sources = []
    recommendation_text = ""

    for step in interaction.steps:
        if step.type == "model_output":
            for content_block in step.content:
                if content_block.type == "text":
                    recommendation_text += content_block.text
                    if content_block.annotations:
                        for annotation in content_block.annotations:
                            if annotation.type == "place_citation":
                                sources.append({
                                    "name": annotation.name,
                                    "url": annotation.url,
                                })

    return recommendation_text, sources


if __name__ == "__main__":
    with open("mock_users.json", "r") as f:
        event_data = json.load(f)

    text, sources = get_grounded_recommendations(event_data)
    print(text)
    print("\nGoogle Maps Sources:")
    for s in sources:
        print(f" - {s['name']}: {s['url']}")