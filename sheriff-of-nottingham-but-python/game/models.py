"""Game models for Sheriff of Nottingham."""

import random
from dataclasses import dataclass, field
from typing import Optional

from game.constants import (
    CONTRABAND,
    HAND_SIZE,
    LEGAL_GOODS,
    STARTING_GOLD,
    GoodType,
    LegalGood,
)


@dataclass
class Card:
    name: str
    good_type: GoodType
    value: int
    penalty: int

    @property
    def is_legal(self) -> bool:
        return self.good_type == GoodType.LEGAL

    @property
    def is_contraband(self) -> bool:
        return self.good_type == GoodType.CONTRABAND

    @property
    def legal_good(self) -> Optional[LegalGood]:
        if self.is_legal:
            return LegalGood(self.name)
        return None

    def __repr__(self) -> str:
        return f"Card({self.name}, {self.value}g)"


class Deck:
    def __init__(self):
        self.draw_pile: list[Card] = []
        self.discard_pile_1: list[Card] = []
        self.discard_pile_2: list[Card] = []
        self._build_deck()

    def _build_deck(self):
        cards = []
        for good, info in LEGAL_GOODS.items():
            for _ in range(info["quantity"]):
                cards.append(Card(good.value, GoodType.LEGAL, info["value"], info["penalty"]))
        for name, info in CONTRABAND.items():
            for _ in range(info["quantity"]):
                cards.append(Card(name, GoodType.CONTRABAND, info["value"], info["penalty"]))
        random.shuffle(cards)
        self.draw_pile = cards

    def setup_discard_piles(self):
        for _ in range(5):
            if self.draw_pile:
                self.discard_pile_1.append(self.draw_pile.pop())
        for _ in range(5):
            if self.draw_pile:
                self.discard_pile_2.append(self.draw_pile.pop())

    def draw_from_pile(self) -> Optional[Card]:
        if not self.draw_pile:
            self._reshuffle()
        if self.draw_pile:
            return self.draw_pile.pop()
        return None

    def draw_from_discard(self, pile_num: int) -> Optional[Card]:
        pile = self.discard_pile_1 if pile_num == 1 else self.discard_pile_2
        if pile:
            return pile.pop()
        return None

    def add_to_discard(self, cards: list[Card], pile_num: int):
        pile = self.discard_pile_1 if pile_num == 1 else self.discard_pile_2
        pile.extend(cards)

    def _reshuffle(self):
        keep_1 = self.discard_pile_1[-5:] if len(self.discard_pile_1) > 5 else []
        keep_2 = self.discard_pile_2[-5:] if len(self.discard_pile_2) > 5 else []
        reshuffle = self.discard_pile_1[:-5] if len(self.discard_pile_1) > 5 else []
        reshuffle += self.discard_pile_2[:-5] if len(self.discard_pile_2) > 5 else []
        random.shuffle(reshuffle)
        self.draw_pile = reshuffle
        self.discard_pile_1 = keep_1
        self.discard_pile_2 = keep_2


@dataclass
class MerchantBag:
    cards: list[Card] = field(default_factory=list)
    declared_good: Optional[LegalGood] = None
    declared_count: int = 0

    def load(self, cards: list[Card]):
        self.cards = list(cards)

    def declare(self, good: LegalGood):
        self.declared_good = good
        self.declared_count = len(self.cards)

    def is_truthful(self) -> bool:
        if not self.declared_good:
            return False
        return all(
            c.is_legal and c.legal_good == self.declared_good
            for c in self.cards
        )

    def get_truthful_cards(self) -> list[Card]:
        if not self.declared_good:
            return []
        return [c for c in self.cards if c.is_legal and c.legal_good == self.declared_good]

    def get_untruthful_cards(self) -> list[Card]:
        if not self.declared_good:
            return list(self.cards)
        return [c for c in self.cards if not (c.is_legal and c.legal_good == self.declared_good)]

    def clear(self):
        self.cards = []
        self.declared_good = None
        self.declared_count = 0


@dataclass
class MerchantStand:
    legal_goods: dict[LegalGood, list[Card]] = field(default_factory=dict)
    contraband: list[Card] = field(default_factory=list)

    def __post_init__(self):
        if not self.legal_goods:
            for good in LegalGood:
                self.legal_goods[good] = []

    def add_legal(self, card: Card):
        if card.legal_good:
            self.legal_goods[card.legal_good].append(card)

    def add_contraband(self, card: Card):
        self.contraband.append(card)

    def add_card(self, card: Card):
        if card.is_legal:
            self.add_legal(card)
        else:
            self.add_contraband(card)

    def count_legal(self, good: LegalGood) -> int:
        return len(self.legal_goods.get(good, []))

    def total_legal_count(self) -> int:
        return sum(len(cards) for cards in self.legal_goods.values())

    def total_contraband_count(self) -> int:
        return len(self.contraband)

    def total_goods_value(self) -> int:
        total = 0
        for cards in self.legal_goods.values():
            total += sum(c.value for c in cards)
        total += sum(c.value for c in self.contraband)
        return total

    def remove_legal(self, good: LegalGood, count: int) -> list[Card]:
        removed = self.legal_goods[good][:count]
        self.legal_goods[good] = self.legal_goods[good][count:]
        return removed

    def remove_contraband(self, count: int) -> list[Card]:
        removed = self.contraband[:count]
        self.contraband = self.contraband[count:]
        return removed


class Player:
    def __init__(self, name: str, is_human: bool = False):
        self.name = name
        self.is_human = is_human
        self.gold = STARTING_GOLD
        self.hand: list[Card] = []
        self.bag = MerchantBag()
        self.stand = MerchantStand()

    def draw_initial_hand(self, deck: Deck):
        for _ in range(HAND_SIZE):
            card = deck.draw_from_pile()
            if card:
                self.hand.append(card)

    def refill_hand(self, deck: Deck):
        while len(self.hand) < HAND_SIZE:
            card = deck.draw_from_pile()
            if card:
                self.hand.append(card)
            else:
                break

    def pay_gold(self, amount: int, recipient: "Player") -> int:
        actual = min(amount, self.gold)
        self.gold -= actual
        remaining = amount - actual
        if remaining > 0:
            paid_goods = self._pay_with_goods(remaining, recipient)
            return actual + paid_goods
        recipient.gold += actual
        return actual

    def _pay_with_goods(self, amount: int, recipient: "Player") -> int:
        paid = 0
        for good in LegalGood:
            while paid < amount and self.stand.legal_goods[good]:
                card = self.stand.legal_goods[good].pop(0)
                recipient.stand.add_legal(card)
                paid += card.value
        while paid < amount and self.stand.contraband:
            card = self.stand.contraband.pop(0)
            recipient.stand.add_contraband(card)
            paid += card.value
        return paid

    def receive_gold(self, amount: int):
        self.gold += amount

    def __repr__(self) -> str:
        return f"Player({self.name}, gold={self.gold}, hand={len(self.hand)})"
