"""End-game scoring screen."""

import tkinter as tk
from game.constants import COLORS, LegalGood


class ScoringScreen(tk.Frame):
    def __init__(self, parent, results: list[dict], on_save_and_menu):
        super().__init__(parent, bg=COLORS["bg"])
        self.results = results
        self.on_save_and_menu = on_save_and_menu
        self._build()

    def _build(self):
        tk.Label(self, text="Game Over!",
                 font=("Georgia", 28, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=15)

        winner = self.results[0]
        tk.Label(self, text=f"{winner['name']} Wins!",
                 font=("Georgia", 20, "bold"), bg=COLORS["bg"],
                 fg=COLORS["accent"]).pack(pady=5)

        # Score table
        table = tk.Frame(self, bg=COLORS["bg"])
        table.pack(pady=15, padx=20)

        headers = ["#", "Player", "Goods", "Gold", "Bonus", "Total"]
        for col, header in enumerate(headers):
            tk.Label(table, text=header, font=("Arial", 11, "bold"),
                     bg=COLORS["bg_light"], fg=COLORS["gold"],
                     width=10, relief="ridge", bd=1).grid(row=0, column=col, sticky="nsew")

        for row, result in enumerate(self.results, 1):
            bg = COLORS["bg_light"] if row % 2 == 0 else COLORS["bg"]
            fg = COLORS["accent"] if row == 1 else "white"
            values = [
                str(result["placement"]),
                result["name"],
                str(result["goods_score"]),
                str(result["gold_score"]),
                str(result["bonus_score"]),
                str(result["total_score"]),
            ]
            for col, val in enumerate(values):
                tk.Label(table, text=val, font=("Arial", 10),
                         bg=bg, fg=fg, width=10, relief="ridge", bd=1
                         ).grid(row=row, column=col, sticky="nsew")

        # Bonus details
        bonus_frame = tk.LabelFrame(self, text="King & Queen Bonuses",
                                     font=("Arial", 10, "bold"),
                                     bg=COLORS["bg_light"], fg=COLORS["gold"])
        bonus_frame.pack(pady=10, padx=20)

        for result in self.results:
            if result["bonus_detail"]:
                details = ", ".join(f"{good}: +{amount}"
                                    for good, amount in result["bonus_detail"].items())
                tk.Label(bonus_frame, text=f"{result['name']}: {details}",
                         font=("Arial", 9), bg=COLORS["bg_light"],
                         fg="white").pack(anchor="w", padx=5, pady=1)

        # Merchant stand details
        stand_frame = tk.LabelFrame(self, text="Merchant Stands",
                                     font=("Arial", 10, "bold"),
                                     bg=COLORS["bg_light"], fg=COLORS["gold"])
        stand_frame.pack(pady=10, padx=20)

        for result in self.results:
            player = result["player"]
            parts = []
            for good in LegalGood:
                count = player.stand.count_legal(good)
                if count > 0:
                    parts.append(f"{good.value}: {count}")
            contra = player.stand.total_contraband_count()
            if contra > 0:
                parts.append(f"Contraband: {contra}")
            text = f"{result['name']}: {', '.join(parts) if parts else 'Empty'}"
            tk.Label(stand_frame, text=text, font=("Arial", 9),
                     bg=COLORS["bg_light"], fg="white").pack(anchor="w", padx=5, pady=1)

        tk.Button(self, text="Save & Return to Menu",
                  command=self.on_save_and_menu,
                  font=("Arial", 12), bg=COLORS["button"], fg="white",
                  width=20).pack(pady=20)
