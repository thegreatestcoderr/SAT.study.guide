import json
import random
from pathlib import Path
from .models import Question

def load_questions(path='data/questions.json'):
    return [Question.from_dict(x) for x in json.loads(Path(path).read_text())]

def filter_questions(bank, section=None, skill=None, difficulty=None, domain=None, exclude_ids=()):
    excluded = set(exclude_ids)
    return [q for q in bank if q.id not in excluded and (section is None or q.section == section) and (skill is None or q.skill == skill) and (difficulty is None or q.difficulty == difficulty) and (domain is None or q.domain == domain)]

def select_questions(bank, count, **filters):
    if count < 1:
        raise ValueError('Count must be positive')
    matches = filter_questions(bank, **filters)
    unique = list({q.id: q for q in matches}.values())
    if len(unique) < count:
        raise ValueError(f'Only {len(unique)} unique questions available; choose fewer or broaden filters.')
    return random.sample(unique, count)

def submit_answer(question, selected_index):
    if selected_index not in range(len(question.choices)):
        raise ValueError('Invalid answer index')
    return {'correct': selected_index == question.correct_index, 'explanation': question.explanation, 'correct_index': question.correct_index}
