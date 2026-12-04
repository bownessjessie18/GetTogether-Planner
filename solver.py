import json

from collections import Counter

AVAILABILITY_SCORES = {
    "free": 2,
    "maybe": 1,
    "no": -100,
}


def solve_constraints(data: dict) -> dict:
    friends = data["friends"]
    candidate_dates = data["candidate_dates"]

    # 1. Score each candidate date
    date_scores = {}
    for date in candidate_dates:
        score = sum(
            AVAILABILITY_SCORES.get(friend["availability"].get(date, "no"), -100)
            for friend in friends
        )
        date_scores[date] = score

    # Pick the date with the highest score
    best_date = max(date_scores, key=date_scores.get)

    # 2. Find the hard budget ceiling (lowest max budget)
    budget_ceiling = min(friend["max_budget_aud"] for friend in friends)

    # 3. Union of all dietary restrictions (everyone must be accommodated)
    dietary_needs = sorted({
        restriction
        for friend in friends
        for restriction in friend["dietary_restrictions"]
    })

    # 4. Tally top cuisines and vibes
    cuisine_counts = Counter(
        cuisine
        for friend in friends
        for cuisine in friend["cuisine_preferences"]
    )
    vibe_counts = Counter(
        vibe
        for friend in friends
        for vibe in friend["vibe_preferences"]
    )

    return {
        "city": data["city"],
        "best_date": best_date,
        "date_scores": date_scores,
        "budget_ceiling_aud": budget_ceiling,
        "dietary_needs": dietary_needs,
        "top_cuisines": [c for c, _ in cuisine_counts.most_common(3)],
        "top_vibes": [v for v, _ in vibe_counts.most_common(3)],
    }


if __name__ == "__main__":
    with open("mock_users.json", "r") as f:
        event_data = json.load(f)

    result = solve_constraints(event_data)
    print(json.dumps(result, indent=2))