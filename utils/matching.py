"""University sport buddy matching: score by shared sports and level."""

def match_score(me, other):
    shared = len(set(me.get("sports", [])) & set(other.get("sports", [])))
    if shared == 0:
        return 0
    score = shared * 30
    if me.get("university") and me["university"] == other.get("university"):
        score += 20
    level_gap = abs(int(me.get("level", 5)) - int(other.get("level", 5)))
    score += max(0, 20 - level_gap * 4)
    return min(score, 100)


def rank_matches(me, others):
    ranked = [(o, match_score(me, o)) for o in others if o.get("name") != me.get("name")]
    return sorted([r for r in ranked if r[1] > 0], key=lambda r: -r[1])
