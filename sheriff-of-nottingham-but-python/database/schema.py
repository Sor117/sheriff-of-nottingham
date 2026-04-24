"""Database schema for Sheriff of Nottingham."""

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS games (
    id SERIAL PRIMARY KEY,
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    num_players INTEGER NOT NULL,
    winner_name VARCHAR(100),
    winner_score INTEGER
);

CREATE TABLE IF NOT EXISTS game_players (
    id SERIAL PRIMARY KEY,
    game_id INTEGER REFERENCES games(id) ON DELETE CASCADE,
    player_name VARCHAR(100) NOT NULL,
    is_human BOOLEAN DEFAULT FALSE,
    final_score INTEGER DEFAULT 0,
    gold_score INTEGER DEFAULT 0,
    goods_score INTEGER DEFAULT 0,
    bonus_score INTEGER DEFAULT 0,
    placement INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS player_stats (
    player_name VARCHAR(100) PRIMARY KEY,
    games_played INTEGER DEFAULT 0,
    games_won INTEGER DEFAULT 0,
    total_score INTEGER DEFAULT 0,
    best_score INTEGER DEFAULT 0,
    last_played TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


def create_tables(connection):
    """Create all database tables."""
    cur = connection.cursor()
    cur.execute(SCHEMA_SQL)
    connection.commit()
    cur.close()
