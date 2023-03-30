from pydantic import BaseModel, Extra
from typing import List
import random


class Image(BaseModel):
    id: int
    path: str | None
    ext: str | None

    class Config:
        fields = {
            "path": {"exclude": True},
            "ext": {"exclude": True},
        }
        extra = Extra.allow


class Card(BaseModel):
    id: int
    img: Image | None
    text: str | None
    owner_id: str | None

    class Config:
        fields = {
            "owner_id": {"exclude": True},
        }
        extra = Extra.allow


class Pack:
    id: int
    name: str
    tags: str
    author: str
    desc: str
    cards1: List[Card]
    cards2: List[Card]

    def __init__(self, id, name, tags, author, desc, cards1, cards2):
        self.id = id
        self.name = name
        self.tags = tags
        self.author = author
        self.desc = desc
        self.cards1 = cards1
        self.cards2 = cards2

    def shuffle(self):
        random.shuffle(self.cards1)
        random.shuffle(self.cards2)
