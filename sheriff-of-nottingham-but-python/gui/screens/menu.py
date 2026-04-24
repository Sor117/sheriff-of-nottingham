"""Main menu screen."""

import tkinter as tk
from game.constants import COLORS


class MenuScreen(tk.Frame):
    def __init__(self, parent, on_new_game, on_history, on_quit):
        super().__init__(parent, bg=COLORS["bg"])
        self.on_new_game = on_new_game
        self.on_history = on_history
        self.on_quit = on_quit
        self._build()

    def _build(self):
        # Title
        title_frame = tk.Frame(self, bg=COLORS["bg"])
        title_frame.pack(expand=True)

        tk.Label(title_frame, text="Sheriff of",
                 font=("Georgia", 18), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=(0, 0))
        tk.Label(title_frame, text="Nottingham",
                 font=("Georgia", 36, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=(0, 10))
        tk.Label(title_frame, text="A Game of Bluffing, Bribes, and Smuggling",
                 font=("Arial", 11, "italic"), bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=(0, 40))

        # Buttons
        btn_style = {"font": ("Arial", 14), "width": 20, "height": 2,
                     "bg": COLORS["button"], "fg": "white",
                     "activebackground": COLORS["button_hover"],
                     "activeforeground": "white", "relief": "raised", "bd": 2}

        tk.Button(title_frame, text="New Game",
                  command=self.on_new_game, **btn_style).pack(pady=8)
        tk.Button(title_frame, text="Game History",
                  command=self.on_history, **btn_style).pack(pady=8)
        tk.Button(title_frame, text="Quit",
                  command=self.on_quit, **btn_style).pack(pady=8)
