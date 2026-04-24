"""Main Tkinter application for Sheriff of Nottingham."""

import tkinter as tk
from game.constants import COLORS
from game.engine import GameEngine
from database.connection import test_connection, init_database
from gui.screens.menu import MenuScreen
from gui.screens.setup import SetupScreen
from gui.screens.game_board import GameBoard
from gui.screens.scoring import ScoringScreen
from gui.screens.history import HistoryScreen


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sheriff of Nottingham")
        self.geometry("1024x720")
        self.minsize(900, 650)
        self.configure(bg=COLORS["bg"])

        self.db_available = init_database()
        if not self.db_available:
            print("Warning: Database not connected. Game history will not be saved.")

        self.current_frame: tk.Frame | None = None
        self.engine: GameEngine | None = None
        self.game_results: list[dict] | None = None

        self._show_menu()

    def _switch_frame(self, new_frame: tk.Frame):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = new_frame
        self.current_frame.pack(fill="both", expand=True)

    def _show_menu(self):
        self._switch_frame(MenuScreen(
            self,
            on_new_game=self._show_setup,
            on_history=self._show_history,
            on_quit=self.destroy,
        ))

    def _show_setup(self):
        self._switch_frame(SetupScreen(
            self,
            on_start_game=self._start_game,
            on_back=self._show_menu,
        ))

    def _start_game(self, player_names: list[str]):
        self.engine = GameEngine(player_names)
        self.engine.setup_game()
        self._switch_frame(GameBoard(
            self,
            engine=self.engine,
            on_game_over=self._show_scoring,
            on_quit=self._show_menu,
        ))

    def _show_scoring(self, results: list[dict]):
        self.game_results = results
        self._switch_frame(ScoringScreen(
            self,
            results=results,
            on_save_and_menu=self._save_and_menu,
        ))

    def _save_and_menu(self):
        if self.game_results and self.db_available:
            try:
                from database.repository import save_game
                winner = self.game_results[0]
                player_results = []
                for r in self.game_results:
                    player_results.append({
                        "name": r["name"],
                        "is_human": r["player"].is_human,
                        "total_score": r["total_score"],
                        "gold_score": r["gold_score"],
                        "goods_score": r["goods_score"],
                        "bonus_score": r["bonus_score"],
                        "placement": r["placement"],
                    })
                save_game(
                    num_players=len(self.game_results),
                    winner_name=winner["name"],
                    winner_score=winner["total_score"],
                    player_results=player_results,
                )
                print("Game saved to database.")
            except Exception as e:
                print(f"Error saving game: {e}")

        self.game_results = None
        self.engine = None
        self._show_menu()

    def _show_history(self):
        self._switch_frame(HistoryScreen(
            self,
            on_back=self._show_menu,
            db_available=self.db_available,
        ))
