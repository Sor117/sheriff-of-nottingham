"""Database repository for Sheriff of Nottingham game records."""

from datetime import datetime
from database.connection import get_connection


def save_game(num_players: int, winner_name: str, winner_score: int,
              player_results: list[dict]) -> int:
    """Save a completed game to the database.

    player_results: list of dicts with keys:
        name, is_human, final_score, gold_score, goods_score, bonus_score, placement
    Returns the game id.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO games (num_players, winner_name, winner_score) VALUES (%s, %s, %s) RETURNING id",
            (num_players, winner_name, winner_score)
        )
        game_id = cur.fetchone()[0]

        for result in player_results:
            cur.execute(
                """INSERT INTO game_players
                   (game_id, player_name, is_human, final_score, gold_score, goods_score, bonus_score, placement)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (game_id, result["name"], result.get("is_human", False),
                 result["total_score"], result["gold_score"],
                 result["goods_score"], result["bonus_score"], result["placement"])
            )

        # Update player stats
        for result in player_results:
            cur.execute(
                """INSERT INTO player_stats (player_name, games_played, games_won, total_score, best_score, last_played)
                   VALUES (%s, 1, %s, %s, %s, CURRENT_TIMESTAMP)
                   ON CONFLICT (player_name) DO UPDATE SET
                       games_played = player_stats.games_played + 1,
                       games_won = player_stats.games_won + %s,
                       total_score = player_stats.total_score + %s,
                       best_score = GREATEST(player_stats.best_score, %s),
                       last_played = CURRENT_TIMESTAMP""",
                (result["name"],
                 1 if result["placement"] == 1 else 0,
                 result["total_score"],
                 result["total_score"],
                 1 if result["placement"] == 1 else 0,
                 result["total_score"],
                 result["total_score"])
            )

        conn.commit()
        cur.close()
        return game_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_game_history(limit: int = 20) -> list[dict]:
    """Get recent game history."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT g.id, g.played_at, g.num_players, g.winner_name, g.winner_score
               FROM games g ORDER BY g.played_at DESC LIMIT %s""",
            (limit,)
        )
        games = []
        for row in cur.fetchall():
            games.append({
                "id": row[0],
                "played_at": row[1],
                "num_players": row[2],
                "winner_name": row[3],
                "winner_score": row[4],
            })
        cur.close()
        return games
    finally:
        conn.close()


def get_game_details(game_id: int) -> list[dict]:
    """Get player details for a specific game."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT player_name, is_human, final_score, gold_score, goods_score, bonus_score, placement
               FROM game_players WHERE game_id = %s ORDER BY placement""",
            (game_id,)
        )
        players = []
        for row in cur.fetchall():
            players.append({
                "name": row[0],
                "is_human": row[1],
                "final_score": row[2],
                "gold_score": row[3],
                "goods_score": row[4],
                "bonus_score": row[5],
                "placement": row[6],
            })
        cur.close()
        return players
    finally:
        conn.close()


def get_player_stats() -> list[dict]:
    """Get all player statistics."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT player_name, games_played, games_won, total_score, best_score, last_played
               FROM player_stats ORDER BY games_won DESC, best_score DESC"""
        )
        stats = []
        for row in cur.fetchall():
            stats.append({
                "name": row[0],
                "games_played": row[1],
                "games_won": row[2],
                "total_score": row[3],
                "best_score": row[4],
                "last_played": row[5],
                "win_rate": (row[2] / row[1] * 100) if row[1] > 0 else 0,
                "avg_score": row[3] // row[1] if row[1] > 0 else 0,
            })
        cur.close()
        return stats
    finally:
        conn.close()
