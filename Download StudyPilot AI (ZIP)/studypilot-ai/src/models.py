from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Question:
    id: str
    section: str
    domain: str
    skill: str
    difficulty: int
    prompt: str
    choices: list[str]
    correct_index: int
    explanation: str
    hint_1: str
    hint_2: str
    source: str = 'original'
    image: Optional[str] = None

    @classmethod
    def from_dict(cls, data):
        q = cls(**data)
        if q.section not in ('math', 'reading-writing') or q.difficulty not in (1, 2, 3) or len(q.choices) != 4 or not 0 <= q.correct_index < 4 or q.source != 'original':
            raise ValueError(f'Invalid question: {q.id}')
        return q
