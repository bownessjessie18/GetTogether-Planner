import pytest
from voter import borda_count

def test_clear_winner():
    ballots = [
        ["Julius Pizzeria", "Happy Boy", "Beccofino"],
        ["Happy Boy", "Julius Pizzeria", "Beccofino"],
        ["Beccofino", "Happy Boy", "Julius Pizzeria"],
        ["Happy Boy", "Beccofino", "Julius Pizzeria"],
        ["Julius Pizzeria", "Happy Boy", "Beccofino"],
    ]
    result = borda_count(ballots)
    assert result["winner"] == "Happy Boy"
    assert result["scores"]["Happy Boy"] == 7
    assert result["tie_broken_by"] is None


def test_tie_broken_by_first_place_votes():
    # A: 2+2+0 = 4 (two 1st-place votes)
    # B: 1+1+2 = 4 (one 1st-place vote)
    ballots = [
        ["A", "B", "C"],
        ["A", "B", "C"],
        ["B", "C", "A"],
    ]
    result = borda_count(ballots)
    assert result["winner"] == "A"
    assert result["tie_broken_by"] == "first_place_votes"


def test_exact_symmetric_tie():
    ballots = [
        ["Venue B", "Venue A"],
        ["Venue A", "Venue B"],
    ]
    result = borda_count(ballots)
    assert result["winner"] == "Venue A"
    assert result["tie_broken_by"] == "alphabetical"


def test_single_voter():
    result = borda_count([["Happy Boy", "Julius Pizzeria"]])
    assert result["winner"] == "Happy Boy"


def test_empty_ballots():
    with pytest.raises(ValueError):
        borda_count([])