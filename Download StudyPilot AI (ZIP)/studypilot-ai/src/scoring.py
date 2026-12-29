from collections import defaultdict

def score_attempts(attempts):
    by_skill = defaultdict(lambda: {'correct': 0, 'total': 0})
    for a in attempts:
        row = by_skill[a['skill']]
        row['total'] += 1
        row['correct'] += int(a['correct'])
    correct = sum(bool(a['correct']) for a in attempts)
    total = len(attempts)
    return {'correct': correct, 'total': total, 'percentage': round(100 * correct / total, 1) if total else 0, 'skills': dict(by_skill), 'average_seconds': round(sum(a.get('seconds', 0) for a in attempts) / total, 1) if total else 0}
