"""Player information panel widget."""

import tkinter as tk
from game.constants import COLORS, LegalGood
from game.models import Player


class PlayerPanel(tk.Frame):
    """Displays a player's public information (gold, merchant stand, role)."""

    def __init__(self, parent, player: Player, is_sheriff: bool = False, **kwargs):
        super().__init__(parent, bg=COLORS["bg_light"], bd=2, relief="groove", **kwargs)
        self.player = player
        self.is_sheriff = is_sheriff
        self._build()

    def _build(self):
        for w in self.winfo_children():
            w.destroy()

        role_color = COLORS["sheriff"] if self.is_sheriff else COLORS["merchant"]
        role_text = "Sheriff" if self.is_sheriff else "Merchant"

        header = tk.Frame(self, bg=role_color)
        header.pack(fill="x", padx=2, pady=2)

        name_label = tk.Label(header, text=self.player.name,
                              font=("Arial", 11, "bold"), bg=role_color, fg="white")
        name_label.pack(side="left", padx=5)

        role_label = tk.Label(header, text=f"[{role_text}]",
                              font=("Arial", 9), bg=role_color, fg="white")
        role_label.pack(side="right", padx=5)

        info = tk.Frame(self, bg=COLORS["bg_light"])
        info.pack(fill="x", padx=4, pady=2)

        tk.Label(info, text=f"Gold: {self.player.gold}",
                 font=("Arial", 10, "bold"), bg=COLORS["bg_light"],
                 fg=COLORS["gold"]).pack(anchor="w")

        # Merchant stand summary
        stand = self.player.stand
        for good in LegalGood:
            count = stand.count_legal(good)
            if count > 0:
                tk.Label(info, text=f"  {good.value}: {count}",
                         font=("Arial", 9), bg=COLORS["bg_light"],
                         fg=COLORS["legal"]).pack(anchor="w")

        contra_count = stand.total_contraband_count()
        if contra_count > 0:
            tk.Label(info, text=f"  Contraband: {contra_count}",
                     font=("Arial", 9), bg=COLORS["bg_light"],
                     fg=COLORS["contraband"]).pack(anchor="w")

    def refresh(self, is_sheriff: bool = False):
        self.is_sheriff = is_sheriff
        self._build()
