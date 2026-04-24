"""AI logic for Sheriff of Nottingham."""

import random
from game.constants import LegalGood, GoodType, HAND_SIZE
from game.models import Card, Player, Deck


class AIPlayer:
    """AI decision-making for both merchant and sheriff roles."""

    @staticmethod
    def market_phase(player: Player, deck: Deck) -> tuple[list[int], list[tuple[str, int]]]:
        """Decide which cards to discard and where to draw from.

        Returns (discard_indices, draw_sources).
        """
        hand = player.hand

        # Strategy: keep cards that form the largest group of same legal good
        # Also keep high-value contraband if we have enough legal cover
        legal_groups: dict[str, list[int]] = {}
        contraband_indices: list[int] = []

        for i, card in enumerate(hand):
            if card.is_legal:
                legal_groups.setdefault(card.name, []).append(i)
            else:
                contraband_indices.append(i)

        # Find the best legal group
        best_group = max(legal_groups.values(), key=len) if legal_groups else []
        best_good = hand[best_group[0]].name if best_group else None

        # Decide what to discard
        discard = []
        keep_set = set(best_group)

        # Keep 1-2 contraband if we have good legal cover (3+ of same type)
        if len(best_group) >= 3 and contraband_indices:
            # Sort contraband by value, keep highest value ones
            sorted_contra = sorted(contraband_indices, key=lambda i: hand[i].value, reverse=True)
            keep_contra = sorted_contra[:min(2, len(sorted_contra))]
            keep_set.update(keep_contra)

        for i in range(len(hand)):
            if i not in keep_set:
                discard.append(i)

        # Limit discards to 5
        discard = discard[:5]

        # Draw from draw pile (simple strategy)
        draw_sources = [("draw", 0) for _ in range(len(discard))]

        return discard, draw_sources

    @staticmethod
    def load_bag(player: Player) -> list[int]:
        """Decide which cards to put in the merchant bag.

        Returns indices of cards to put in bag.
        """
        hand = player.hand

        # Count legal goods by type
        legal_groups: dict[str, list[int]] = {}
        contraband_indices: list[int] = []

        for i, card in enumerate(hand):
            if card.is_legal:
                legal_groups.setdefault(card.name, []).append(i)
            else:
                contraband_indices.append(i)

        # Find largest legal group
        best_group_name = max(legal_groups, key=lambda k: len(legal_groups[k])) if legal_groups else None
        best_group = legal_groups.get(best_group_name, []) if best_group_name else []

        # Decision: honest or bluff?
        bluff_chance = 0.3  # 30% chance to include contraband

        bag_indices = list(best_group[:5])  # Up to 5 of the best legal good

        if random.random() < bluff_chance and contraband_indices:
            # Replace some legal goods with contraband
            num_contra = min(random.randint(1, 2), len(contraband_indices))
            # Remove some from bag to make room
            while len(bag_indices) + num_contra > 5 and bag_indices:
                bag_indices.pop()
            bag_indices.extend(contraband_indices[:num_contra])

        # Ensure we have at least 1 card
        if not bag_indices:
            # Just put any card
            bag_indices = [0]

        # Cap at 5
        bag_indices = bag_indices[:5]
        return bag_indices

    @staticmethod
    def declare(player: Player) -> LegalGood:
        """Decide what to declare.

        Must declare one type of legal good. Usually declare the majority type in bag.
        """
        bag = player.bag.cards

        # Count legal goods in bag
        legal_counts: dict[LegalGood, int] = {}
        for card in bag:
            if card.is_legal and card.legal_good:
                legal_counts[card.legal_good] = legal_counts.get(card.legal_good, 0) + 1

        if legal_counts:
            # Declare the most common legal good in the bag
            return max(legal_counts, key=legal_counts.get)
        else:
            # All contraband - pick a random legal good to declare
            return random.choice(list(LegalGood))

    @staticmethod
    def sheriff_decision(sheriff: Player, merchant: Player) -> tuple[bool, int]:
        """Decide whether to inspect a merchant's bag and/or accept a bribe.

        Returns (should_inspect, bribe_demand).
        bribe_demand: amount of gold the sheriff demands (0 = no bribe requested).
        """
        bag = merchant.bag
        declared = bag.declared_good
        declared_count = bag.declared_count

        # Suspicion factors
        suspicion = 0.0

        # Large bags are more suspicious
        if declared_count >= 4:
            suspicion += 0.2
        if declared_count == 5:
            suspicion += 0.1

        # If declaring chickens (high value), more suspicious
        if declared == LegalGood.CHICKENS:
            suspicion += 0.15

        # Random factor
        suspicion += random.uniform(-0.1, 0.2)

        # Base inspection chance
        inspect_chance = 0.3 + suspicion

        should_inspect = random.random() < min(inspect_chance, 0.7)

        # Bribe demand (simplified)
        if should_inspect:
            bribe_demand = random.randint(3, 8)
        else:
            bribe_demand = 0

        return should_inspect, bribe_demand

    @staticmethod
    def respond_to_bribe(sheriff: Player, merchant: Player, bribe_amount: int) -> bool:
        """Decide whether to accept a bribe from a merchant.

        Higher bribes are more likely to be accepted.
        """
        if bribe_amount <= 0:
            return False

        # Accept threshold based on suspicion and bribe amount
        bag_size = merchant.bag.declared_count
        threshold = 3 + bag_size  # Bigger bags need bigger bribes

        if bribe_amount >= threshold:
            return random.random() < 0.8  # 80% chance to accept good bribe
        elif bribe_amount >= threshold // 2:
            return random.random() < 0.4  # 40% chance for medium bribe
        else:
            return random.random() < 0.1  # 10% chance for low bribe

    @staticmethod
    def offer_bribe(merchant: Player) -> int:
        """Decide how much gold to offer as a bribe when AI is a merchant.

        Returns the bribe amount (0 = no bribe).
        """
        bag = merchant.bag

        # If telling truth, less likely to bribe
        if bag.is_truthful():
            if random.random() < 0.8:
                return 0  # Usually don't bribe when honest
            return random.randint(1, 3)  # Small bribe to seem suspicious

        # Has contraband - willing to bribe more
        contraband_value = sum(c.value for c in bag.get_untruthful_cards())
        max_bribe = min(contraband_value // 2, merchant.gold // 3)
        if max_bribe <= 0:
            return 0

        return random.randint(1, max(1, max_bribe))
