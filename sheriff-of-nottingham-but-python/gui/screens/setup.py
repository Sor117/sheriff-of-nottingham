"""Game setup screen - choose players and start game."""

import tkinter as tk
from game.constants import COLORS


DEFAULT_NAMES = ["Player 1", "Player 2", "Player 3", "Player 4", "Player 5"]


class SetupScreen(tk.Frame):
    def __init__(self, parent, on_start_game, on_back):
        super().__init__(parent, bg=COLORS["bg"])
        self.on_start_game = on_start_game
        self.on_back = on_back
        self.player_count = tk.IntVar(value=4)
        self.name_vars: list[tk.StringVar] = []
        self._build()

    def _build(self):
        tk.Label(self, text="Game Setup",
                 font=("Georgia", 24, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=20)

        # Player count
        count_frame = tk.Frame(self, bg=COLORS["bg"])
        count_frame.pack(pady=15)
        tk.Label(count_frame, text="Number of Players:",
                 font=("Arial", 12), bg=COLORS["bg"],
                 fg="white").pack(side="left", padx=5)
        for n in [3, 4, 5]:
            tk.Radiobutton(count_frame, text=str(n), variable=self.player_count,
                           value=n, font=("Arial", 12), bg=COLORS["bg"],
                           fg="white", selectcolor=COLORS["bg_light"],
                           activebackground=COLORS["bg"],
                           activeforeground="white").pack(side="left", padx=10)

        # Player name entries
        self.names_frame = tk.Frame(self, bg=COLORS["bg"])
        self.names_frame.pack(pady=15)
        self._update_name_fields()
        self.player_count.trace_add("write", lambda *a: self._update_name_fields())

        # Buttons
        btn_frame = tk.Frame(self, bg=COLORS["bg"])
        btn_frame.pack(pady=20)

        btn_style = {"font": ("Arial", 12), "width": 12, "height": 2,
                     "relief": "raised", "bd": 2}

        tk.Button(btn_frame, text="Start Game", command=self._start,
                  bg=COLORS["legal"], fg="white",
                  activebackground="#66BB6A", **btn_style).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Back", command=self.on_back,
                  bg=COLORS["button"], fg="white",
                  activebackground=COLORS["button_hover"], **btn_style).pack(side="left", padx=10)

    def _update_name_fields(self):
        for w in self.names_frame.winfo_children():
            w.destroy()
        self.name_vars = []
        count = self.player_count.get()

        tk.Label(self.names_frame, text="Player Names:",
                 font=("Arial", 11, "bold"), bg=COLORS["bg"],
                 fg="white").pack(pady=5)

        for i in range(count):
            var = tk.StringVar(value=DEFAULT_NAMES[i])
            self.name_vars.append(var)
            row = tk.Frame(self.names_frame, bg=COLORS["bg"])
            row.pack(pady=3)
            tk.Label(row, text=f"Player {i + 1}:",
                     font=("Arial", 10), bg=COLORS["bg"],
                     fg="white", width=8, anchor="e").pack(side="left", padx=5)
            tk.Entry(row, textvariable=var,
                     font=("Arial", 11), width=20).pack(side="left", padx=5)

    def _start(self):
        names = []
        for i, var in enumerate(self.name_vars):
            name = var.get().strip()
            if not name:
                name = DEFAULT_NAMES[i]
            names.append(name)
        # Ensure unique names
        seen: set[str] = set()
        for i, name in enumerate(names):
            original = name
            suffix = 2
            while name in seen:
                name = f"{original} ({suffix})"
                suffix += 1
            names[i] = name
            seen.add(name)
        self.on_start_game(names)
