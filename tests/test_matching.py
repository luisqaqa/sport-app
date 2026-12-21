from utils.matching import match_score, rank_matches

ME = {"name": "我", "university": "示範大學", "sports": ["籃球", "跑步"], "level": 5}

def test_shared_sport_scores():
    other = {"name": "阿明", "university": "示範大學", "sports": ["籃球"], "level": 5}
    assert match_score(ME, other) == 70

def test_no_shared_sport_zero():
    assert match_score(ME, {"name": "x", "sports": ["游泳"], "level": 5}) == 0

def test_rank():
    others = [{"name": "a", "sports": ["籃球", "跑步"], "level": 5},
              {"name": "b", "sports": ["跑步"], "level": 9}]
    assert rank_matches(ME, others)[0][0]["name"] == "a"
