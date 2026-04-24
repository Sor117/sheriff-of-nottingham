"""Scoring system for Sheriff of Nottingham."""

from game.constants import KING_QUEEN_BONUSES, LegalGood
from game.models import Player


def calculate_king_queen_bonuses(players: list[Player]) -> dict[str, dict[str, int]]:
    """Calculate King and Queen bonuses for each legal good type.

    Returns dict mapping player name -> {good_name: bonus_amount}.
    """
    bonuses: dict[str, dict[str, int]] = {p.name: {} for p in players}

    for good in LegalGood:
        king_bonus, queen_bonus = KING_QUEEN_BONUSES[good]
        counts = [(p.name, p.stand.count_legal(good)) for p in players]
        counts.sort(key=lambda x: x[1], reverse=True)

        if counts[0][1] == 0:
            continue

        # Find king(s)
        king_count = counts[0][1]
        kings = [name for name, count in counts if count == king_count]

        if len(kings) > 1:
            # Tie for king: split king + queen bonus equally
            total = king_bonus + queen_bonus
            split = total // len(kings)
            for name in kings:
                bonuses[name][good.value] = split
        else:
            # Single king
            bonuses[kings[0]][good.value] = king_bonus

            # Find queen(s)
            remaining = [(name, count) for name, count in counts if name != kings[0] and count > 0]
            if remaining:
                queen_count = remaining[0][1]
                queens = [name for name, count in remaining if count == queen_count]
                if len(queens) > 1:
                    split = queen_bonus // len(queens)
                    for name in queens:
                        bonuses[name][good.value] = split
                else:
                    bonuses[queens[0]][good.value] = queen_bonus

    return bonuses


def calculate_final_scores(players: list[Player]) -> list[dict]:
    """Calculate final scores for all players.

    Returns list of dicts with player info and score breakdown, sorted by score desc.
    """
    bonuses = calculate_king_queen_bonuses(players)
    results = []

    for player in players:
        goods_score = player.stand.total_goods_value()
        gold_score = player.gold
        bonus_score = sum(bonuses[player.name].values())
        total = goods_score + gold_score + bonus_score

        results.append({
            "player": player,
            "name": player.name,
            "goods_score": goods_score,
            "gold_score": gold_score,
            "bonus_score": bonus_score,
            "bonus_detail": bonuses[player.name],
            "total_score": total,
            "legal_count": player.stand.total_legal_count(),
            "contraband_count": player.stand.total_contraband_count(),
        })

    # Sort by total score, then legal goods count, then contraband count
    results.sort(key=lambda x: (x["total_score"], x["legal_count"], x["contraband_count"]), reverse=True)

    for i, r in enumerate(results):
        r["placement"] = i + 1

    return results
