"""Dialog popups for Sheriff of Nottingham."""

import tkinter as tk
from tkinter import simpledialog, messagebox
from game.constants import COLORS


class BribeDialog(simpledialog.Dialog):
    """Dialog for offering a bribe to the Sheriff."""

    def __init__(self, parent, merchant_name: str, max_gold: int, title="Offer Bribe"):
        self.merchant_name = merchant_name
        self.max_gold = max_gold
        self.result_amount = 0
        super().__init__(parent, title=title)

    def body(self, master):
        tk.Label(master, text=f"Offer a bribe to let {self.merchant_name}'s bag pass.",
                 font=("Arial", 10)).pack(pady=5)
        tk.Label(master, text=f"Your gold: {self.max_gold}",
                 font=("Arial", 10, "bold")).pack(pady=2)

        self.amount_var = tk.IntVar(value=0)
        frame = tk.Frame(master)
        frame.pack(pady=5)
        tk.Label(frame, text="Amount:", font=("Arial", 10)).pack(side="left")
        self.spinbox = tk.Spinbox(frame, from_=0, to=self.max_gold,
                                   textvariable=self.amount_var, width=5,
                                   font=("Arial", 12))
        self.spinbox.pack(side="left", padx=5)
        return self.spinbox

    def apply(self):
        self.result_amount = self.amount_var.get()


class InspectionResultDialog(tk.Toplevel):
    """Dialog showing the result of a bag inspection."""

    def __init__(self, parent, merchant_name: str, was_inspected: bool,
                 was_truthful: bool, truthful_cards: list, confiscated_cards: list,
                 penalty: int, penalty_to: str):
        super().__init__(parent)
        self.title("Inspection Result")
        self.geometry("400x350")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.transient(parent)
        self.grab_set()

        tk.Label(self, text=f"{merchant_name}'s Bag",
                 font=("Arial", 14, "bold"), bg=COLORS["bg"],
                 fg="white").pack(pady=10)

        if not was_inspected:
            tk.Label(self, text="The Sheriff let this bag pass!",
                     font=("Arial", 11), bg=COLORS["bg"],
                     fg=COLORS["legal"]).pack(pady=5)
            all_cards = truthful_cards
            if all_cards:
                tk.Label(self, text="Contents delivered to market:",
                         font=("Arial", 10), bg=COLORS["bg"], fg="white").pack(pady=2)
                self._show_cards(all_cards)
        elif was_truthful:
            tk.Label(self, text="Truthful! Sheriff pays the penalty!",
                     font=("Arial", 11, "bold"), bg=COLORS["bg"],
                     fg=COLORS["legal"]).pack(pady=5)
            tk.Label(self, text=f"Sheriff pays {penalty} gold to {merchant_name}",
                     font=("Arial", 10), bg=COLORS["bg"],
                     fg=COLORS["gold"]).pack(pady=2)
            self._show_cards(truthful_cards)
        else:
            tk.Label(self, text="Caught lying!",
                     font=("Arial", 11, "bold"), bg=COLORS["bg"],
                     fg=COLORS["contraband"]).pack(pady=5)
            if truthful_cards:
                tk.Label(self, text="Allowed through:",
                         font=("Arial", 10), bg=COLORS["bg"], fg=COLORS["legal"]).pack(pady=2)
                self._show_cards(truthful_cards)
            if confiscated_cards:
                tk.Label(self, text="Confiscated:",
                         font=("Arial", 10), bg=COLORS["bg"], fg=COLORS["contraband"]).pack(pady=2)
                self._show_cards(confiscated_cards)
            tk.Label(self, text=f"{merchant_name} pays {penalty} gold fine to {penalty_to}",
                     font=("Arial", 10), bg=COLORS["bg"],
                     fg=COLORS["gold"]).pack(pady=2)

        tk.Button(self, text="OK", command=self.destroy,
                  font=("Arial", 11), width=10).pack(pady=15)

    def _show_cards(self, cards):
        counts: dict[str, int] = {}
        for c in cards:
            counts[c.name] = counts.get(c.name, 0) + 1
        text = ", ".join(f"{v}x {k}" for k, v in counts.items())
        tk.Label(self, text=text, font=("Arial", 10),
                 bg=COLORS["bg"], fg="white").pack()


def show_info(parent, title: str, message: str):
    messagebox.showinfo(title, message, parent=parent)


def show_error(parent, title: str, message: str):
    messagebox.showerror(title, message, parent=parent)


def ask_yes_no(parent, title: str, message: str) -> bool:
    return messagebox.askyesno(title, message, parent=parent)
