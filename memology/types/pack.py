from dataclasses import dataclass
import random
from typing import List


@dataclass
class Card:
    id: int
    path: str | None
    text: str | None


class Pack:
    cards1: List[Card]
    cards2: List[Card]

    def __init__(self, name, cards1, cards2):
        self.name = name
        self.cards1 = cards1
        self.cards2 = cards2

    def shuffle(self):
        random.shuffle(self.cards1)
        random.shuffle(self.cards2)
