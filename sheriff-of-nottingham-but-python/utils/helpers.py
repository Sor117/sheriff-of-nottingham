"""Utility functions for Sheriff of Nottingham."""

from game.constants import LegalGood


def format_gold(amount: int) -> str:
    return f"{amount} Gold"


def format_card_list(cards) -> str:
    if not cards:
        return "None"
    counts: dict[str, int] = {}
    for card in cards:
        counts[card.name] = counts.get(card.name, 0) + 1
    parts = [f"{count}x {name}" for name, count in counts.items()]
    return ", ".join(parts)


def legal_good_display_name(good: LegalGood) -> str:
    return good.value
