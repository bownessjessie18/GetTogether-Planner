
def borda_count(ballots: list[list[str]]) -> dict():
    
    if not ballots:
        raise ValueError("Ballots cannot be empty")
    # dictionaries to track the vote
    # keys will be string (venue name) and the value is a number
    scores: dict[str, int] = {}
    first_place_vote: dict[str, int] = {}
    
    
    
    for ballot in ballots:
        n = len(ballot) # how many venue are in the ballot
        for rank, venue in enumerate(ballot):
            points = n - 1 - rank
            scores[venue] = scores.get(venue, 0) + points 
            # look up the venue in the score dictionary, if its the first
            # time the venue has appeared, we returns 0
            if rank == 0:
                first_place_vote[venue] = first_place_vote.get(venue,0) + 1
            else:
                first_place_vote.setdefault(venue, 0)
                
    max_score = max(scores.values())  # take the max of the value pair
    top_venues = [v for v, s in scores.items() if s == max_score]
    
    # no tie 
    if len(top_venues) == 1:
        return{
            "winner": top_venues[0],
            "scores": scores,
            "first_place_votes": first_place_vote,
            "tie_broken_by": None
        }
    
    # we do have a tie breaker, choose the most 1st place vote
    
    max_first = max(first_place_vote[v] for v in top_venues)
    # the above is a generator expression,
    # looks up the 1st place vote count only for the tied venues in top_venues and find the highest count
    top_by_first = [v for v in top_venues if first_place_vote[v] == max_first]
    
    if len(top_by_first) == 1:
        return{
            "winner": top_venues[0],
            "scores": scores,
            "first_place_votes": first_place_vote,
            "tie_broken_by": "first_place_votes"
        }
    
    winner = sorted(top_by_first)[0]
    return {
        "winner": winner,
        "scores": scores,
        "first_place_votes": first_place_vote,
        "tie_broken_by": "alphabetical",
    }
    
                
    
    