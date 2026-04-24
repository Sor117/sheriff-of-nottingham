"""Game engine for Sheriff of Nottingham."""

from enum import Enum
from typing import Optional, Callable

from game.constants import SHERIFF_ROUNDS, MAX_BAG_SIZE, MIN_BAG_SIZE, LegalGood
from game.models import Card, Deck, Player, MerchantBag


class GamePhase(Enum):
    SETUP = "setup"
    MARKET = "market"
    LOAD_BAG = "load_bag"
    DECLARATION = "declaration"
    INSPECTION = "inspection"
    END_OF_ROUND = "end_of_round"
    GAME_OVER = "game_over"


class InspectionResult:
    def __init__(self, merchant: Player, inspected: bool, was_truthful: bool,
                 truthful_cards: list[Card], confiscated_cards: list[Card],
                 penalty_paid: int, penalty_to: str):
        self.merchant = merchant
        self.inspected = inspected
        self.was_truthful = was_truthful
        self.truthful_cards = truthful_cards
        self.confiscated_cards = confiscated_cards
        self.penalty_paid = penalty_paid
        self.penalty_to = penalty_to


class GameEngine:
    def __init__(self, player_names: list[str]):
        self.deck = Deck()
        self.players: list[Player] = []
        self.sheriff_index = 0
        self.current_merchant_index = 0
        self.phase = GamePhase.SETUP
        self.round_number = 0
        self.sheriff_rotation_count = 0
        self.total_sheriff_rounds = 0
        self.inspection_results: list[InspectionResult] = []
        self.market_done_players: set[str] = set()

        for name in player_names:
            self.players.append(Player(name, is_human=True))

        num_players = len(self.players)
        self.total_sheriff_rounds = SHERIFF_ROUNDS.get(num_players, 2) * num_players

    @property
    def sheriff(self) -> Player:
        return self.players[self.sheriff_index]

    @property
    def merchants(self) -> list[Player]:
        return [p for i, p in enumerate(self.players) if i != self.sheriff_index]

    @property
    def current_merchant(self) -> Optional[Player]:
        merchants = self.merchants
        if 0 <= self.current_merchant_index < len(merchants):
            return merchants[self.current_merchant_index]
        return None

    def setup_game(self):
        self.deck.setup_discard_piles()
        for player in self.players:
            player.draw_initial_hand(self.deck)
        self.sheriff_index = 0
        self.round_number = 1
        self.sheriff_rotation_count = 0
        self.phase = GamePhase.MARKET
        self.current_merchant_index = 0
        self.market_done_players = set()

    # --- Phase 1: Market ---

    def market_discard_and_draw(self, player: Player, discard_indices: list[int],
                                 draw_sources: list[tuple[str, int]]) -> list[Card]:
        """Player discards cards and draws new ones.

        discard_indices: indices in player's hand to discard
        draw_sources: list of ("pile", pile_num) or ("draw",) tuples

        Returns the drawn cards.
        """
        discarded = [player.hand[i] for i in sorted(discard_indices, reverse=True)]
        for i in sorted(discard_indices, reverse=True):
            player.hand.pop(i)

        drawn = []
        for source in draw_sources:
            if source[0] == "discard":
                card = self.deck.draw_from_discard(source[1])
            else:
                card = self.deck.draw_from_pile()
            if card:
                player.hand.append(card)
                drawn.append(card)

        # Place discards on chosen pile (default pile 1)
        if discarded:
            self.deck.add_to_discard(discarded, 1)

        self.market_done_players.add(player.name)
        return drawn

    def is_market_complete(self) -> bool:
        return all(m.name in self.market_done_players for m in self.merchants)

    def advance_from_market(self):
        self.phase = GamePhase.LOAD_BAG
        self.current_merchant_index = 0

    # --- Phase 2: Load Bag ---

    def load_bag(self, player: Player, card_indices: list[int]) -> bool:
        if not (MIN_BAG_SIZE <= len(card_indices) <= MAX_BAG_SIZE):
            return False
        cards = [player.hand[i] for i in sorted(card_indices, reverse=True)]
        for i in sorted(card_indices, reverse=True):
            player.hand.pop(i)
        player.bag.load(cards)
        return True

    def all_bags_loaded(self) -> bool:
        return all(len(m.bag.cards) > 0 for m in self.merchants)

    def advance_from_load_bag(self):
        self.phase = GamePhase.DECLARATION
        self.current_merchant_index = 0

    # --- Phase 3: Declaration ---

    def make_declaration(self, player: Player, declared_good: LegalGood):
        player.bag.declare(declared_good)

    def all_declared(self) -> bool:
        return all(m.bag.declared_good is not None for m in self.merchants)

    def advance_from_declaration(self):
        self.phase = GamePhase.INSPECTION
        self.current_merchant_index = 0
        self.inspection_results = []

    # --- Phase 4: Inspection ---

    def inspect_bag(self, merchant: Player) -> InspectionResult:
        bag = merchant.bag
        sheriff = self.sheriff

        if bag.is_truthful():
            # Sheriff pays penalty for each card
            total_penalty = sum(c.penalty for c in bag.cards)
            sheriff.pay_gold(total_penalty, merchant)
            for card in bag.cards:
                merchant.stand.add_card(card)
            result = InspectionResult(
                merchant=merchant, inspected=True, was_truthful=True,
                truthful_cards=list(bag.cards), confiscated_cards=[],
                penalty_paid=total_penalty, penalty_to=merchant.name
            )
        else:
            truthful = bag.get_truthful_cards()
            confiscated = bag.get_untruthful_cards()
            total_fine = sum(c.penalty for c in confiscated)

            for card in truthful:
                merchant.stand.add_card(card)
            self.deck.add_to_discard(confiscated, 1)
            merchant.pay_gold(total_fine, sheriff)

            result = InspectionResult(
                merchant=merchant, inspected=True, was_truthful=False,
                truthful_cards=truthful, confiscated_cards=confiscated,
                penalty_paid=total_fine, penalty_to=sheriff.name
            )

        bag.clear()
        self.inspection_results.append(result)
        return result

    def let_pass(self, merchant: Player) -> InspectionResult:
        bag = merchant.bag
        for card in bag.cards:
            merchant.stand.add_card(card)

        result = InspectionResult(
            merchant=merchant, inspected=False, was_truthful=bag.is_truthful(),
            truthful_cards=list(bag.cards), confiscated_cards=[],
            penalty_paid=0, penalty_to=""
        )
        bag.clear()
        self.inspection_results.append(result)
        return result

    def all_inspected(self) -> bool:
        return len(self.inspection_results) == len(self.merchants)

    def advance_from_inspection(self):
        self.phase = GamePhase.END_OF_ROUND

    # --- Phase 5: End of Round ---

    def end_round(self):
        self.sheriff_rotation_count += 1

        if self.sheriff_rotation_count >= self.total_sheriff_rounds:
            self.phase = GamePhase.GAME_OVER
            return

        self.sheriff_index = (self.sheriff_index + 1) % len(self.players)
        self.round_number += 1

        # All players refill hand
        for player in self.players:
            player.refill_hand(self.deck)

        # Reset for next round
        self.phase = GamePhase.MARKET
        self.current_merchant_index = 0
        self.market_done_players = set()
        self.inspection_results = []
        for player in self.players:
            player.bag.clear()

    def is_game_over(self) -> bool:
        return self.phase == GamePhase.GAME_OVER
