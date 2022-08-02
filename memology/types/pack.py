from dataclasses import dataclass
import random
from typing import List


@dataclass
class Card:
    id: int
    img_url: str | None
    text: str | None


class Pack:
    cards1: List[Card]
    cards2: List[Card]
    pack_uuid: str

    def __init__(self, pack_name, cards1, cards2):
        self.pack_name = pack_name
        self.cards1 = cards1
        self.cards2 = cards2

    def shuffle(self):
        random.shuffle(self.cards1)
        random.shuffle(self.cards2)
