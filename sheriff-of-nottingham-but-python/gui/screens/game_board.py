"""Main game board screen that orchestrates all game phases (hot-seat multiplayer)."""

import tkinter as tk
from game.constants import COLORS, LegalGood
from game.engine import GameEngine, GamePhase
from game.scoring import calculate_final_scores
from gui.widgets.card import CardWidget
from gui.widgets.player_panel import PlayerPanel
from gui.widgets.dialogs import InspectionResultDialog, show_info


class GameBoard(tk.Frame):
    def __init__(self, parent, engine: GameEngine, on_game_over, on_quit):
        super().__init__(parent, bg=COLORS["bg"])
        self.engine = engine
        self.on_game_over = on_game_over
        self.on_quit = on_quit
        self.selected_indices: set[int] = set()
        self.player_panels: list[PlayerPanel] = []
        self.active_player = None
        self.transition_overlay = None
        self.countdown_after_id = None

        self._build_layout()
        self._start_phase()

    def _build_layout(self):
        # Top bar: round info + phase
        self.top_bar = tk.Frame(self, bg=COLORS["bg_light"], height=50)
        self.top_bar.pack(fill="x", padx=5, pady=5)
        self.top_bar.pack_propagate(False)

        self.round_label = tk.Label(self.top_bar, text="", font=("Arial", 12, "bold"),
                                     bg=COLORS["bg_light"], fg="white")
        self.round_label.pack(side="left", padx=10)

        self.phase_label = tk.Label(self.top_bar, text="", font=("Arial", 12),
                                     bg=COLORS["bg_light"], fg=COLORS["accent"])
        self.phase_label.pack(side="left", padx=10)

        self.sheriff_label = tk.Label(self.top_bar, text="", font=("Arial", 11),
                                       bg=COLORS["bg_light"], fg=COLORS["sheriff"])
        self.sheriff_label.pack(side="right", padx=10)

        # Middle: split into left (players) and right (action area)
        self.middle = tk.Frame(self, bg=COLORS["bg"])
        self.middle.pack(fill="both", expand=True, padx=5, pady=5)

        # Left panel: player info
        self.left_panel = tk.Frame(self.middle, bg=COLORS["bg"], width=200)
        self.left_panel.pack(side="left", fill="y", padx=(0, 5))
        self.left_panel.pack_propagate(False)

        # Right panel: action area
        self.right_panel = tk.Frame(self.middle, bg=COLORS["bg"])
        self.right_panel.pack(side="left", fill="both", expand=True)

        # Bottom: active player's hand
        self.bottom = tk.Frame(self, bg=COLORS["bg_light"], height=160)
        self.bottom.pack(fill="x", padx=5, pady=5)
        self.bottom.pack_propagate(False)

    # ---- UI helpers ----

    def _update_top_bar(self):
        e = self.engine
        self.round_label.config(text=f"Round {e.round_number} / {e.total_sheriff_rounds}")

        phase_names = {
            GamePhase.MARKET: "Phase 1: Market",
            GamePhase.LOAD_BAG: "Phase 2: Load Bag",
            GamePhase.DECLARATION: "Phase 3: Declaration",
            GamePhase.INSPECTION: "Phase 4: Inspection",
            GamePhase.END_OF_ROUND: "End of Round",
            GamePhase.GAME_OVER: "Game Over!",
        }
        self.phase_label.config(text=phase_names.get(e.phase, ""))
        self.sheriff_label.config(text=f"Sheriff: {e.sheriff.name}")

    def _update_player_panels(self):
        for w in self.left_panel.winfo_children():
            w.destroy()
        self.player_panels = []

        tk.Label(self.left_panel, text="Players", font=("Arial", 12, "bold"),
                 bg=COLORS["bg"], fg="white").pack(pady=5)

        for player in self.engine.players:
            is_sheriff = (player == self.engine.sheriff)
            panel = PlayerPanel(self.left_panel, player, is_sheriff)
            panel.pack(fill="x", pady=3, padx=3)
            self.player_panels.append(panel)

    def _update_hand_display(self):
        for w in self.bottom.winfo_children():
            w.destroy()

        if not self.active_player:
            return

        player = self.active_player
        hand_frame = tk.Frame(self.bottom, bg=COLORS["bg_light"])
        hand_frame.pack(fill="both", expand=True, padx=5, pady=5)

        tk.Label(hand_frame, text=f"{player.name}'s Hand:",
                 font=("Arial", 10, "bold"),
                 bg=COLORS["bg_light"], fg="white").pack(anchor="w")

        cards_frame = tk.Frame(hand_frame, bg=COLORS["bg_light"])
        cards_frame.pack(fill="x", pady=5)

        for i, card in enumerate(player.hand):
            selected = i in self.selected_indices
            cw = CardWidget(cards_frame, card=card, face_up=True,
                           selectable=(self.engine.phase in (GamePhase.MARKET, GamePhase.LOAD_BAG)),
                           selected=selected,
                           on_click=self._on_card_click, index=i)
            cw.pack(side="left", padx=3)

    def _on_card_click(self, index: int, selected: bool):
        if selected:
            self.selected_indices.add(index)
        else:
            self.selected_indices.discard(index)

    def _clear_action_area(self):
        for w in self.right_panel.winfo_children():
            w.destroy()

    def _clear_hand_area(self):
        for w in self.bottom.winfo_children():
            w.destroy()

    # ---- Turn Transition (5-second countdown) ----

    def _show_turn_transition(self, player, callback, role_text=""):
        """Show a full-screen 5-second countdown before a player's turn."""
        self.active_player = player

        if self.countdown_after_id:
            self.after_cancel(self.countdown_after_id)
            self.countdown_after_id = None

        if self.transition_overlay:
            self.transition_overlay.destroy()

        self._clear_hand_area()

        self.transition_overlay = tk.Frame(self, bg="#1a1a2e")
        self.transition_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.transition_overlay.lift()

        tk.Label(self.transition_overlay, text="Pass the device to",
                 font=("Arial", 16), bg="#1a1a2e", fg="white"
                 ).pack(pady=(150, 5))

        tk.Label(self.transition_overlay, text=player.name,
                 font=("Georgia", 32, "bold"), bg="#1a1a2e",
                 fg=COLORS["gold"]).pack(pady=10)

        if role_text:
            tk.Label(self.transition_overlay, text=role_text,
                     font=("Arial", 13), bg="#1a1a2e",
                     fg=COLORS["accent"]).pack(pady=5)

        self.countdown_label = tk.Label(self.transition_overlay, text="5",
                 font=("Arial", 52, "bold"), bg="#1a1a2e",
                 fg=COLORS["accent"])
        self.countdown_label.pack(pady=30)

        tk.Label(self.transition_overlay,
                 text="Look away, other players!",
                 font=("Arial", 11, "italic"), bg="#1a1a2e", fg="gray"
                 ).pack(pady=10)

        self._run_countdown(5, callback)

    def _run_countdown(self, seconds, callback):
        if seconds <= 0:
            if self.transition_overlay:
                self.transition_overlay.destroy()
                self.transition_overlay = None
            callback()
            return
        self.countdown_label.config(text=str(seconds))
        self.countdown_after_id = self.after(
            1000, lambda: self._run_countdown(seconds - 1, callback))

    # ---- Phase dispatcher ----

    def _start_phase(self):
        self._update_top_bar()
        self._update_player_panels()
        self.selected_indices = set()
        self._clear_action_area()
        self._clear_hand_area()

        e = self.engine
        if e.phase == GamePhase.MARKET:
            self._show_market_phase()
        elif e.phase == GamePhase.LOAD_BAG:
            self._show_load_bag_phase()
        elif e.phase == GamePhase.DECLARATION:
            self._show_declaration_phase()
        elif e.phase == GamePhase.INSPECTION:
            self._show_inspection_phase()
        elif e.phase == GamePhase.END_OF_ROUND:
            self._show_end_of_round()
        elif e.phase == GamePhase.GAME_OVER:
            self._handle_game_over()

    # ---- Phase 1: Market ----

    def _show_market_phase(self):
        e = self.engine
        remaining = [m for m in e.merchants if m.name not in e.market_done_players]

        if not remaining:
            e.advance_from_market()
            self._start_phase()
            return

        merchant = remaining[0]
        self._show_turn_transition(
            merchant,
            lambda: self._show_player_market(merchant),
            role_text="Merchant - Market Phase")

    def _show_player_market(self, player):
        self.active_player = player
        self.selected_indices = set()
        self._update_top_bar()
        self._update_player_panels()
        self._update_hand_display()
        self._clear_action_area()

        action = tk.Frame(self.right_panel, bg=COLORS["bg"])
        action.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(action, text=f"{player.name}'s Market Phase",
                 font=("Arial", 16, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=10)
        tk.Label(action,
                 text="Select cards to discard (up to 5), then draw replacements.",
                 font=("Arial", 10), bg=COLORS["bg"],
                 fg="white", justify="center").pack(pady=5)

        # Show discard piles
        piles_frame = tk.Frame(action, bg=COLORS["bg"])
        piles_frame.pack(pady=10)

        for pile_num, pile in [(1, self.engine.deck.discard_pile_1),
                               (2, self.engine.deck.discard_pile_2)]:
            pile_f = tk.LabelFrame(piles_frame, text=f"Discard Pile {pile_num}",
                                    font=("Arial", 9), bg=COLORS["bg_light"],
                                    fg="white")
            pile_f.pack(side="left", padx=10, pady=5)
            if pile:
                top_card = pile[-1]
                CardWidget(pile_f, card=top_card, face_up=True).pack(padx=5, pady=5)
                tk.Label(pile_f, text=f"({len(pile)} cards)",
                         font=("Arial", 8), bg=COLORS["bg_light"],
                         fg="white").pack()
            else:
                tk.Label(pile_f, text="Empty", font=("Arial", 9),
                         bg=COLORS["bg_light"], fg="gray").pack(padx=20, pady=20)

        tk.Button(action, text="Discard Selected & Draw from Deck",
                  command=lambda: self._do_player_market_draw(player),
                  font=("Arial", 11), bg=COLORS["legal"], fg="white",
                  width=30).pack(pady=5)

        tk.Button(action, text="Skip (Keep Current Hand)",
                  command=lambda: self._do_player_market_skip(player),
                  font=("Arial", 10), bg=COLORS["button"], fg="white",
                  width=30).pack(pady=5)

    def _do_player_market_draw(self, player):
        indices = sorted(self.selected_indices)
        if len(indices) > 5:
            show_info(self, "Error", "You can only discard up to 5 cards.")
            return
        draw_sources = [("draw", 0) for _ in range(len(indices))]
        self.engine.market_discard_and_draw(player, indices, draw_sources)
        self._after_market_turn()

    def _do_player_market_skip(self, player):
        self.engine.market_done_players.add(player.name)
        self._after_market_turn()

    def _after_market_turn(self):
        if self.engine.is_market_complete():
            self.engine.advance_from_market()
        self._start_phase()

    # ---- Phase 2: Load Bag ----

    def _show_load_bag_phase(self):
        e = self.engine
        remaining = [m for m in e.merchants if len(m.bag.cards) == 0]

        if not remaining:
            if e.all_bags_loaded():
                e.advance_from_load_bag()
            self._start_phase()
            return

        merchant = remaining[0]
        self._show_turn_transition(
            merchant,
            lambda: self._show_player_load_bag(merchant),
            role_text="Merchant - Load Your Bag")

    def _show_player_load_bag(self, player):
        self.active_player = player
        self.selected_indices = set()
        self._update_top_bar()
        self._update_player_panels()
        self._clear_action_area()

        action = tk.Frame(self.right_panel, bg=COLORS["bg"])
        action.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(action, text=f"{player.name}: Load Your Merchant Bag",
                 font=("Arial", 16, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=10)
        tk.Label(action, text="Select 1-5 cards from your hand to place in your bag.",
                 font=("Arial", 10), bg=COLORS["bg"],
                 fg="white").pack(pady=5)

        self.bag_count_label = tk.Label(action, text="Selected: 0 cards",
                                         font=("Arial", 11), bg=COLORS["bg"],
                                         fg=COLORS["accent"])
        self.bag_count_label.pack(pady=5)

        # Override card click to update count
        def updated_click(index, selected):
            self._on_card_click(index, selected)
            self.bag_count_label.config(
                text=f"Selected: {len(self.selected_indices)} cards")
        self._on_card_click_override = updated_click
        self._update_hand_with_override()

        tk.Button(action, text="Close Bag",
                  command=lambda: self._do_player_load_bag(player),
                  font=("Arial", 12), bg=COLORS["accent"], fg="white",
                  width=20).pack(pady=15)

    def _update_hand_with_override(self):
        for w in self.bottom.winfo_children():
            w.destroy()

        if not self.active_player:
            return

        player = self.active_player
        hand_frame = tk.Frame(self.bottom, bg=COLORS["bg_light"])
        hand_frame.pack(fill="both", expand=True, padx=5, pady=5)

        tk.Label(hand_frame, text=f"{player.name}'s Hand:",
                 font=("Arial", 10, "bold"),
                 bg=COLORS["bg_light"], fg="white").pack(anchor="w")

        cards_frame = tk.Frame(hand_frame, bg=COLORS["bg_light"])
        cards_frame.pack(fill="x", pady=5)

        for i, card in enumerate(player.hand):
            selected = i in self.selected_indices
            cw = CardWidget(cards_frame, card=card, face_up=True,
                           selectable=True, selected=selected,
                           on_click=self._on_card_click_override, index=i)
            cw.pack(side="left", padx=3)

    def _on_card_click_override(self, index, selected):
        self._on_card_click(index, selected)

    def _do_player_load_bag(self, player):
        indices = sorted(self.selected_indices)
        if not (1 <= len(indices) <= 5):
            show_info(self, "Error", "You must select 1-5 cards for your bag.")
            return
        if not self.engine.load_bag(player, indices):
            show_info(self, "Error", "Invalid bag selection.")
            return
        if self.engine.all_bags_loaded():
            self.engine.advance_from_load_bag()
        self._start_phase()

    # ---- Phase 3: Declaration ----

    def _show_declaration_phase(self):
        e = self.engine
        remaining = [m for m in e.merchants if m.bag.declared_good is None]

        if not remaining:
            if e.all_declared():
                e.advance_from_declaration()
            self._start_phase()
            return

        merchant = remaining[0]
        self._show_turn_transition(
            merchant,
            lambda: self._show_player_declaration(merchant),
            role_text="Merchant - Make Your Declaration")

    def _show_player_declaration(self, player):
        self.active_player = player
        self._update_top_bar()
        self._update_player_panels()
        self._update_hand_display()
        self._clear_action_area()

        action = tk.Frame(self.right_panel, bg=COLORS["bg"])
        action.pack(fill="both", expand=True, padx=10, pady=10)

        bag_count = len(player.bag.cards)

        tk.Label(action, text=f"{player.name}: Make Your Declaration",
                 font=("Arial", 16, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=10)
        tk.Label(action,
                 text=f"You have {bag_count} cards in your bag.\n"
                      f"Declare ONE type of legal good.",
                 font=("Arial", 10), bg=COLORS["bg"],
                 fg="white", justify="center").pack(pady=5)

        # Show what's in the bag (only this player sees it)
        bag_frame = tk.LabelFrame(action, text="Your Bag Contents (secret!)",
                                   font=("Arial", 9), bg=COLORS["bg_light"],
                                   fg="white")
        bag_frame.pack(pady=10)
        cards_row = tk.Frame(bag_frame, bg=COLORS["bg_light"])
        cards_row.pack(padx=5, pady=5)
        for card in player.bag.cards:
            CardWidget(cards_row, card=card, face_up=True).pack(side="left", padx=2)

        tk.Label(action, text="Declare:", font=("Arial", 12, "bold"),
                 bg=COLORS["bg"], fg="white").pack(pady=(10, 5))

        btn_frame = tk.Frame(action, bg=COLORS["bg"])
        btn_frame.pack()
        for good in LegalGood:
            tk.Button(btn_frame, text=f"{bag_count} {good.value}",
                      command=lambda g=good: self._do_player_declare(player, g),
                      font=("Arial", 11), bg=COLORS["legal"], fg="white",
                      width=15).pack(pady=3)

    def _do_player_declare(self, player, good):
        self.engine.make_declaration(player, good)
        if self.engine.all_declared():
            self.engine.advance_from_declaration()
        self._start_phase()

    # ---- Phase 4: Inspection ----

    def _show_inspection_phase(self):
        e = self.engine

        if e.all_inspected():
            e.advance_from_inspection()
            self._show_results_summary()
            return

        sheriff = e.sheriff
        self._show_turn_transition(
            sheriff,
            self._show_sheriff_inspection,
            role_text="Sheriff - Inspection Phase")

    def _show_sheriff_inspection(self):
        """Sheriff inspects merchants one by one."""
        e = self.engine
        self.active_player = e.sheriff
        self._update_top_bar()
        self._update_player_panels()
        self._update_hand_display()

        inspected_names = {r.merchant.name for r in e.inspection_results}
        remaining = [m for m in e.merchants if m.name not in inspected_names]

        if not remaining:
            e.advance_from_inspection()
            self._show_results_summary()
            return

        merchant = remaining[0]
        self._show_merchant_inspection(merchant)

    def _show_merchant_inspection(self, merchant):
        self._clear_action_area()
        action = tk.Frame(self.right_panel, bg=COLORS["bg"])
        action.pack(fill="both", expand=True, padx=10, pady=10)

        sheriff = self.engine.sheriff
        bag = merchant.bag

        tk.Label(action, text=f"Sheriff {sheriff.name}",
                 font=("Arial", 16, "bold"), bg=COLORS["bg"],
                 fg=COLORS["sheriff"]).pack(pady=10)

        tk.Label(action, text=f"{merchant.name} declares:",
                 font=("Arial", 12), bg=COLORS["bg"], fg="white").pack(pady=5)
        tk.Label(action, text=f'"{bag.declared_count} {bag.declared_good.value}"',
                 font=("Arial", 14, "bold"), bg=COLORS["bg"],
                 fg=COLORS["accent"]).pack(pady=5)

        btn_frame = tk.Frame(action, bg=COLORS["bg"])
        btn_frame.pack(pady=15)

        tk.Button(btn_frame, text="Let Pass",
                  command=lambda: self._sheriff_let_pass(merchant),
                  font=("Arial", 12), bg=COLORS["legal"], fg="white",
                  width=15).pack(side="left", padx=10)

        tk.Button(btn_frame, text="Inspect Bag!",
                  command=lambda: self._sheriff_inspect(merchant),
                  font=("Arial", 12), bg=COLORS["contraband"], fg="white",
                  width=15).pack(side="left", padx=10)

    def _sheriff_let_pass(self, merchant):
        result = self.engine.let_pass(merchant)
        InspectionResultDialog(
            self, merchant.name, False, result.was_truthful,
            result.truthful_cards, result.confiscated_cards,
            result.penalty_paid, result.penalty_to
        )
        self._update_player_panels()
        self._continue_inspection()

    def _sheriff_inspect(self, merchant):
        result = self.engine.inspect_bag(merchant)
        InspectionResultDialog(
            self, merchant.name, True, result.was_truthful,
            result.truthful_cards, result.confiscated_cards,
            result.penalty_paid, result.penalty_to
        )
        self._update_player_panels()
        self._continue_inspection()

    def _continue_inspection(self):
        e = self.engine
        inspected_names = {r.merchant.name for r in e.inspection_results}
        remaining = [m for m in e.merchants if m.name not in inspected_names]

        if not remaining:
            e.advance_from_inspection()
            self._show_results_summary()
        else:
            self._show_merchant_inspection(remaining[0])

    # ---- Results Summary ----

    def _show_results_summary(self):
        self._clear_action_area()
        self._clear_hand_area()
        self.active_player = None

        action = tk.Frame(self.right_panel, bg=COLORS["bg"])
        action.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(action, text="Round Results",
                 font=("Arial", 16, "bold"), bg=COLORS["bg"],
                 fg=COLORS["gold"]).pack(pady=10)

        for result in self.engine.inspection_results:
            m = result.merchant
            frame = tk.Frame(action, bg=COLORS["bg_light"], bd=1, relief="solid")
            frame.pack(fill="x", pady=3, padx=10)

            if result.inspected:
                if result.was_truthful:
                    status = "Truthful! Sheriff paid penalty."
                    color = COLORS["legal"]
                else:
                    status = f"Caught! Fined {result.penalty_paid}g."
                    color = COLORS["contraband"]
            else:
                status = "Passed without inspection."
                color = "white"

            tk.Label(frame, text=f"{m.name}: {status}",
                     font=("Arial", 10), bg=COLORS["bg_light"],
                     fg=color).pack(anchor="w", padx=5, pady=3)

        tk.Button(action, text="Continue",
                  command=self._do_end_round,
                  font=("Arial", 12), bg=COLORS["button"], fg="white",
                  width=15).pack(pady=15)

    # ---- Phase 5: End of Round ----

    def _show_end_of_round(self):
        self._do_end_round()

    def _do_end_round(self):
        self.engine.end_round()
        if self.engine.is_game_over():
            self._handle_game_over()
        else:
            self._start_phase()

    # ---- Game Over ----

    def _handle_game_over(self):
        results = calculate_final_scores(self.engine.players)
        self.on_game_over(results)
