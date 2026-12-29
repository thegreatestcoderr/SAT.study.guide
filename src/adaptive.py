def adapt(history, difficulty=2, skill=None):
    """Transparent heuristic, not the College Board algorithm."""
    recent = [a for a in history if a['skill'] == skill]
    if len(recent) >= 2 and all(not a['correct'] for a in recent[-2:]):
        return max(1, difficulty - 1), 'Two incorrect answers: lower difficulty; keep this skill.', skill
    if len(recent) >= 2 and all(a['correct'] and a.get('hints', 0) <= 1 for a in recent[-2:]):
        new = min(3, difficulty + 1)
        if len(recent) >= 3 and all(a['correct'] for a in recent[-3:]):
            return new, 'Three correct in this skill: consider a related skill.', 'related skill'
        return new, 'Two correct with at most one hint each: raise difficulty.', skill
    return difficulty, 'Insufficient evidence to change difficulty.', skill
