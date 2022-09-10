from dataclasses import Field
from pydantic import BaseModel, Extra, Field
from typing import List
import random


class Card(BaseModel):
    id: int
    path: str | None
    text: str | None
    _owner_id: str | None
    class Config:
        fields = {'_owner_id': {'exclude': True}}
        extra = Extra.allow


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
