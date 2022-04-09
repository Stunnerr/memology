from dataclasses import dataclass


class Card:
    owner_id: str = ""
    uid: str = ""

@dataclass
class TextCard(Card):
    text: str = ""

@dataclass
class ImageCard(Card):
    img: str = ""