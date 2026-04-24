"""Game history and player statistics screen."""

import tkinter as tk
from game.constants import COLORS


class HistoryScreen(tk.Frame):
    def __init__(self, parent, on_back, db_available: bool = True):
        super().__init__(parent, bg=COLORS["bg"])
        self.on_back = on_back
        self.db_available = db_available
        self._build()

    def _build(self):
        tk.Label(self, text="Game History",
                 font=("Georgia", 24, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=15)

        if not self.db_available:
            tk.Label(self, text="Database not connected.\nNo history available.",
                     font=("Arial", 12), bg=COLORS["bg"],
                     fg=COLORS["contraband"], justify="center").pack(pady=20)
            tk.Button(self, text="Back", command=self.on_back,
                      font=("Arial", 12), bg=COLORS["button"], fg="white",
                      width=12).pack(pady=10)
            return

        # Notebook-style tabs using frames
        tab_frame = tk.Frame(self, bg=COLORS["bg"])
        tab_frame.pack(fill="x", padx=20)

        self.content_frame = tk.Frame(self, bg=COLORS["bg"])
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Button(tab_frame, text="Recent Games",
                  command=self._show_games,
                  font=("Arial", 10), bg=COLORS["button"], fg="white",
                  width=15).pack(side="left", padx=5)
        tk.Button(tab_frame, text="Player Stats",
                  command=self._show_stats,
                  font=("Arial", 10), bg=COLORS["button"], fg="white",
                  width=15).pack(side="left", padx=5)

        self._show_games()

        tk.Button(self, text="Back", command=self.on_back,
                  font=("Arial", 12), bg=COLORS["button"], fg="white",
                  width=12).pack(pady=10)

    def _show_games(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

        try:
            from database.repository import get_game_history
            games = get_game_history()
        except Exception as e:
            tk.Label(self.content_frame, text=f"Error loading history: {e}",
                     font=("Arial", 10), bg=COLORS["bg"],
                     fg=COLORS["contraband"]).pack(pady=10)
            return

        if not games:
            tk.Label(self.content_frame, text="No games played yet!",
                     font=("Arial", 12), bg=COLORS["bg"],
                     fg="white").pack(pady=20)
            return

        # Table header
        table = tk.Frame(self.content_frame, bg=COLORS["bg"])
        table.pack(fill="x")

        headers = ["Date", "Players", "Winner", "Score"]
        for col, h in enumerate(headers):
            tk.Label(table, text=h, font=("Arial", 10, "bold"),
                     bg=COLORS["bg_light"], fg=COLORS["gold"],
                     width=18, relief="ridge", bd=1).grid(row=0, column=col, sticky="nsew")

        for row, game in enumerate(games, 1):
            bg = COLORS["bg_light"] if row % 2 == 0 else COLORS["bg"]
            date_str = game["played_at"].strftime("%Y-%m-%d %H:%M") if game["played_at"] else "N/A"
            values = [date_str, str(game["num_players"]),
                      game["winner_name"] or "N/A", str(game["winner_score"] or 0)]
            for col, val in enumerate(values):
                tk.Label(table, text=val, font=("Arial", 9),
                         bg=bg, fg="white", width=18, relief="ridge", bd=1
                         ).grid(row=row, column=col, sticky="nsew")

    def _show_stats(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

        try:
            from database.repository import get_player_stats
            stats = get_player_stats()
        except Exception as e:
            tk.Label(self.content_frame, text=f"Error loading stats: {e}",
                     font=("Arial", 10), bg=COLORS["bg"],
                     fg=COLORS["contraband"]).pack(pady=10)
            return

        if not stats:
            tk.Label(self.content_frame, text="No player statistics yet!",
                     font=("Arial", 12), bg=COLORS["bg"],
                     fg="white").pack(pady=20)
            return

        table = tk.Frame(self.content_frame, bg=COLORS["bg"])
        table.pack(fill="x")

        headers = ["Player", "Games", "Wins", "Win Rate", "Avg Score", "Best"]
        for col, h in enumerate(headers):
            tk.Label(table, text=h, font=("Arial", 10, "bold"),
                     bg=COLORS["bg_light"], fg=COLORS["gold"],
                     width=12, relief="ridge", bd=1).grid(row=0, column=col, sticky="nsew")

        for row, s in enumerate(stats, 1):
            bg = COLORS["bg_light"] if row % 2 == 0 else COLORS["bg"]
            values = [s["name"], str(s["games_played"]), str(s["games_won"]),
                      f"{s['win_rate']:.0f}%", str(s["avg_score"]), str(s["best_score"])]
            for col, val in enumerate(values):
                tk.Label(table, text=val, font=("Arial", 9),
                         bg=bg, fg="white", width=12, relief="ridge", bd=1
                         ).grid(row=row, column=col, sticky="nsew")
