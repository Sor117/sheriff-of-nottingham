"""Game constants for Sheriff of Nottingham."""

from enum import Enum


class GoodType(Enum):
    LEGAL = "legal"
    CONTRABAND = "contraband"


class LegalGood(Enum):
    APPLES = "Apples"
    CHEESE = "Cheese"
    BREAD = "Bread"
    CHICKENS = "Chickens"


# Card definitions: (name, type, value, penalty, quantity)
LEGAL_GOODS = {
    LegalGood.APPLES: {"value": 2, "penalty": 4, "quantity": 48},
    LegalGood.CHEESE: {"value": 3, "penalty": 6, "quantity": 36},
    LegalGood.BREAD: {"value": 3, "penalty": 6, "quantity": 36},
    LegalGood.CHICKENS: {"value": 4, "penalty": 8, "quantity": 24},
}

CONTRABAND = {
    "Pepper": {"value": 6, "penalty": 10, "quantity": 22},
    "Mead": {"value": 7, "penalty": 12, "quantity": 21},
    "Silk": {"value": 8, "penalty": 14, "quantity": 12},
    "Crossbows": {"value": 9, "penalty": 16, "quantity": 5},
}

# King/Queen bonuses: (king_bonus, queen_bonus)
KING_QUEEN_BONUSES = {
    LegalGood.APPLES: (20, 10),
    LegalGood.CHEESE: (15, 10),
    LegalGood.BREAD: (15, 10),
    LegalGood.CHICKENS: (10, 5),
}

STARTING_GOLD = 50
HAND_SIZE = 6
MIN_BAG_SIZE = 1
MAX_BAG_SIZE = 5
INITIAL_DISCARD_SIZE = 5

# Sheriff rounds per player
SHERIFF_ROUNDS = {3: 3, 4: 2, 5: 2}

# Gold coin denominations
COIN_DENOMINATIONS = {1: 39, 5: 42, 20: 17, 50: 12}

# Colors for GUI
COLORS = {
    "legal": "#4CAF50",
    "contraband": "#F44336",
    "gold": "#FFD700",
    "bg": "#2C1810",
    "bg_light": "#3E2723",
    "text": "#FFFFFF",
    "text_dark": "#1A1A1A",
    "button": "#8D6E63",
    "button_hover": "#A1887F",
    "accent": "#FF8F00",
    "sheriff": "#7B1FA2",
    "merchant": "#1565C0",
}
