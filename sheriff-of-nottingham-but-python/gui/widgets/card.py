"""Card widget for displaying game cards."""

import tkinter as tk
from game.constants import COLORS, GoodType


class CardWidget(tk.Frame):
    """A clickable card widget that displays a game card."""

    def __init__(self, parent, card=None, face_up=True, selectable=False,
                 selected=False, on_click=None, index=0, **kwargs):
        super().__init__(parent, **kwargs)
        self.card = card
        self.face_up = face_up
        self.selectable = selectable
        self.selected = selected
        self.on_click = on_click
        self.index = index

        self.config(
            width=80, height=120,
            relief="raised", bd=2,
            cursor="hand2" if selectable else ""
        )
        self.pack_propagate(False)

        self._draw()

        if selectable:
            self.bind("<Button-1>", self._on_click)
            for child in self.winfo_children():
                child.bind("<Button-1>", self._on_click)

    def _draw(self):
        for widget in self.winfo_children():
            widget.destroy()

        if not self.face_up or not self.card:
            self.config(bg="#4A148C")
            tk.Label(self, text="?", font=("Arial", 24, "bold"),
                     bg="#4A148C", fg="white").pack(expand=True)
            return

        bg = COLORS["legal"] if self.card.good_type == GoodType.LEGAL else COLORS["contraband"]
        if self.selected:
            bg = COLORS["accent"]

        self.config(bg=bg)

        tk.Label(self, text=self.card.name, font=("Arial", 9, "bold"),
                 bg=bg, fg="white", wraplength=70).pack(pady=(8, 2))

        tk.Label(self, text=f"{self.card.value}g", font=("Arial", 14, "bold"),
                 bg=bg, fg=COLORS["gold"]).pack(pady=2)

        type_text = "Legal" if self.card.is_legal else "Contra"
        tk.Label(self, text=type_text, font=("Arial", 7),
                 bg=bg, fg="white").pack()

        tk.Label(self, text=f"Pen: {self.card.penalty}", font=("Arial", 7),
                 bg=bg, fg="#FFCCCC").pack(pady=(2, 4))

    def _on_click(self, event=None):
        if self.selectable and self.on_click:
            self.selected = not self.selected
            self._draw()
            self.on_click(self.index, self.selected)

    def set_selected(self, selected: bool):
        self.selected = selected
        self._draw()
