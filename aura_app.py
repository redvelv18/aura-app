import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("aura_data.db")

PENALTY_PRESETS = [
    ("Being late", -15),
    ("Cancelling plans / task", -20),
    ("Failing a task / goal", -25),
    ("Procrastinating / delaying", -10),
    ("Doomscrolling / distraction", -10),
]


class AuraApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Aura")
        # if you wanna changr size you can do it here !!
        self.geometry("360x600")
        # only here not anywhere else !! 
        self.resizable(False, False)
        self.attributes("-topmost", True)
        # remove the line above this if you don't want you app to float above other apps

        self.bg_dark = "#121216"
        self.card_bg = "#1C1C22"
        self.sidebar_bg = "#16161B"
        self.fg_main = "#F4F4F6"
        self.fg_muted = "#8E8E98"
        self.green = "#22C55E"
        self.green_hover = "#16A34A"
        self.red = "#EF4444"
        self.red_hover = "#DC2626"
        self.accent = "#3B82F6"

        self.configure(bg=self.bg_dark)

        self.conn = sqlite3.connect(DB_PATH)
        self._init_db()

        self.sidebar_open = False
        self.current_view = "aura"

        self._build_layout()
        self.show_aura_view()

    def _init_db(self):
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS aura_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    delta INTEGER NOT NULL,
                    reason TEXT NOT NULL
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS checklist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    checked INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    def _build_layout(self):
        self.topbar = tk.Frame(self, bg=self.bg_dark, height=50)
        self.topbar.pack(fill="x", padx=14, pady=(10, 0))
        self.topbar.pack_propagate(False)

        self.menu_btn = tk.Button(
            self.topbar,
            text="☰",
            font=("Segoe UI", 16),
            bg=self.bg_dark,
            fg=self.fg_main,
            activebackground=self.card_bg,
            activeforeground=self.fg_main,
            bd=0,
            cursor="hand2",
            command=self.toggle_sidebar,
        )
        self.menu_btn.pack(side="left")

        self.header_label = tk.Label(
            self.topbar,
            text="AURA",
            font=("Segoe UI", 11, "bold"),
            bg=self.bg_dark,
            fg=self.fg_muted,
        )
        self.header_label.pack(side="left", padx=12)

        self.content = tk.Frame(self, bg=self.bg_dark)
        self.content.pack(fill="both", expand=True)

        # sidebar
        self.sidebar = tk.Frame(
            self,
            bg=self.sidebar_bg,
            width=210,
            highlightthickness=1,
            highlightbackground="#2A2A32",
        )
        self._build_sidebar()

    def _build_sidebar(self):
        top = tk.Frame(self.sidebar, bg=self.sidebar_bg)
        top.pack(fill="x", padx=14, pady=14)

        tk.Label(
            top,
            text="MENU",
            font=("Segoe UI", 10, "bold"),
            bg=self.sidebar_bg,
            fg=self.fg_muted,
        ).pack(side="left")

        tk.Button(
            top,
            text="✕",
            font=("Segoe UI", 12),
            bg=self.sidebar_bg,
            fg=self.fg_muted,
            activebackground=self.sidebar_bg,
            activeforeground=self.fg_main,
            bd=0,
            cursor="hand2",
            command=self.close_sidebar,
        ).pack(side="right")

        self._sidebar_item("Aura Counter", self.show_aura_view)
        self._sidebar_item("Checklist", self.show_checklist_view)
        self._sidebar_item("Aura History", self.show_log_view)

    def _sidebar_item(self, label, command):
        btn = tk.Button(
            self.sidebar,
            text=label,
            font=("Segoe UI", 11),
            bg=self.sidebar_bg,
            fg=self.fg_main,
            activebackground=self.card_bg,
            activeforeground=self.fg_main,
            anchor="w",
            padx=18,
            pady=12,
            bd=0,
            cursor="hand2",
            command=lambda: [self.close_sidebar(), command()],
        )
        btn.pack(fill="x")

    def toggle_sidebar(self):
        if self.sidebar_open:
            self.close_sidebar()
        else:
            self.sidebar.place(x=0, y=0, relheight=1.0)
            self.sidebar.lift()
            self.sidebar_open = True

    def close_sidebar(self):
        self.sidebar.place_forget()
        self.sidebar_open = False

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # ------------------------- aura display
    def show_aura_view(self):
        self.current_view = "aura"
        self.header_label.config(text="AURA METER")
        self._clear_content()

        total = self._get_total_aura()
        score_color = self.green if total >= 0 else self.red

        center_frame = tk.Frame(self.content, bg=self.bg_dark)
        center_frame.pack(expand=True, fill="both", padx=20)

        tk.Label(
            center_frame,
            text="CURRENT AURA",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_dark,
            fg=self.fg_muted,
        ).pack(pady=(65, 4))

        self.aura_label = tk.Label(
            center_frame,
            text=f"{total:+d}" if total != 0 else "0",
            font=("Segoe UI", 64, "bold"),
            bg=self.bg_dark,
            fg=score_color,
        )
        self.aura_label.pack(pady=(0, 8))

        last = self.conn.execute(
            "SELECT delta, reason FROM aura_log ORDER BY id DESC LIMIT 1"
        ).fetchone()
        last_text = f"Last: {last[0]:+d} ({last[1]})" if last else "No entries yet"
        self.last_label = tk.Label(
            center_frame,
            text=last_text,
            font=("Segoe UI", 9),
            bg=self.bg_dark,
            fg=self.fg_muted,
            wraplength=290,
        )
        self.last_label.pack(pady=(0, 30))

        # buttons
        btn_frame = tk.Frame(self.content, bg=self.bg_dark)
        btn_frame.pack(fill="x", padx=22, pady=(0, 32))

        plus_btn = tk.Button(
            btn_frame,
            text="+ AURA",
            font=("Segoe UI", 14, "bold"),
            bg=self.green,
            fg="#052E16",
            activebackground=self.green_hover,
            activeforeground="#052E16",
            bd=0,
            pady=14,
            cursor="hand2",
            command=self.open_add_aura_modal,
        )
        plus_btn.pack(fill="x", pady=(0, 12))

        minus_btn = tk.Button(
            btn_frame,
            text="- AURA",
            font=("Segoe UI", 14, "bold"),
            bg=self.red,
            fg="#FFFFFF",
            activebackground=self.red_hover,
            activeforeground="#FFFFFF",
            bd=0,
            pady=14,
            cursor="hand2",
            command=self.open_minus_aura_modal,
        )
        minus_btn.pack(fill="x")

    def _get_total_aura(self) -> int:
        row = self.conn.execute("SELECT COALESCE(SUM(delta), 0) FROM aura_log").fetchone()
        return int(row[0])

    def _record_aura(self, delta: int, reason: str):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self.conn:
            self.conn.execute(
                "INSERT INTO aura_log (created_at, delta, reason) VALUES (?, ?, ?)",
                (now, delta, reason.strip()),
            )
        if self.current_view == "aura":
            self.show_aura_view()

    # ------------------------------ plus aura
    def open_add_aura_modal(self):
        modal = tk.Toplevel(self)
        modal.title("Gain Aura")
        modal.geometry("360x600")
        modal.resizable(False, False)
        modal.configure(bg=self.card_bg)
        modal.transient(self)
        modal.grab_set()

        tk.Label(
            modal,
            text="What did you do?",
            font=("Segoe UI", 12, "bold"),
            bg=self.card_bg,
            fg=self.fg_main,
        ).pack(anchor="w", padx=18, pady=(18, 6))

        reason_entry = tk.Entry(
            modal,
            font=("Segoe UI", 11),
            bg=self.bg_dark,
            fg=self.fg_main,
            insertbackground=self.fg_main,
            bd=0,
        )
        reason_entry.pack(fill="x", padx=18, ipady=8)
        reason_entry.focus_set()

        tk.Label(
            modal,
            text="Aura points gained:",
            font=("Segoe UI", 10),
            bg=self.card_bg,
            fg=self.fg_muted,
        ).pack(anchor="w", padx=18, pady=(14, 6))

        pts_frame = tk.Frame(modal, bg=self.card_bg)
        pts_frame.pack(fill="x", padx=18)

        pts_var = tk.StringVar(value="15")
        pts_entry = tk.Entry(
            pts_frame,
            textvariable=pts_var,
            font=("Segoe UI", 11, "bold"),
            width=8,
            bg=self.bg_dark,
            fg=self.green,
            insertbackground=self.fg_main,
            bd=0,
            justify="center",
        )
        pts_entry.pack(side="left", ipady=6)

        for quick in (10, 25, 50):
            tk.Button(
                pts_frame,
                text=f"+{quick}",
                font=("Segoe UI", 9, "bold"),
                bg=self.bg_dark,
                fg=self.fg_main,
                bd=0,
                padx=10,
                pady=6,
                cursor="hand2",
                command=lambda q=quick: pts_var.set(str(q)),
            ).pack(side="left", padx=(8, 0))

        def submit(event=None):
            reason = reason_entry.get().strip() or "Good deed / task completed"
            try:
                val = abs(int(pts_var.get()))
                if val == 0:
                    return
            except ValueError:
                messagebox.showerror("Invalid Number", "Enter a whole number for aura points.")
                return
            self._record_aura(val, reason)
            modal.destroy()

        modal.bind("<Return>", submit)

        tk.Button(
            modal,
            text="Add Aura",
            font=("Segoe UI", 11, "bold"),
            bg=self.green,
            fg="#052E16",
            bd=0,
            pady=10,
            cursor="hand2",
            command=submit,
        ).pack(fill="x", padx=18, pady=(18, 12))

    # ------------------------------------------- minus aura
    def open_minus_aura_modal(self):
        modal = tk.Toplevel(self)
        modal.title("Lose Aura")
        modal.geometry("360x600")
        modal.resizable(False, False)
        modal.configure(bg=self.card_bg)
        modal.transient(self)
        modal.grab_set()

        tk.Label(
            modal,
            text="Why did you lose aura?",
            font=("Segoe UI", 12, "bold"),
            bg=self.card_bg,
            fg=self.fg_main,
        ).pack(anchor="w", padx=18, pady=(16, 10))

        # Quick select preset buttons
        for label, penalty in PENALTY_PRESETS:
            row_btn = tk.Button(
                modal,
                text=f"{label}   ({penalty})",
                font=("Segoe UI", 10),
                bg=self.bg_dark,
                fg=self.fg_main,
                activebackground=self.red,
                activeforeground="#FFFFFF",
                anchor="w",
                padx=12,
                pady=8,
                bd=0,
                cursor="hand2",
                command=lambda l=label, p=penalty: [self._record_aura(p, l), modal.destroy()],
            )
            row_btn.pack(fill="x", padx=18, pady=3)

        tk.Label(
            modal,
            text="Or custom penalty:",
            font=("Segoe UI", 9),
            bg=self.card_bg,
            fg=self.fg_muted,
        ).pack(anchor="w", padx=18, pady=(12, 4))

        custom_frame = tk.Frame(modal, bg=self.card_bg)
        custom_frame.pack(fill="x", padx=18)

        custom_reason = tk.Entry(
            custom_frame,
            font=("Segoe UI", 10),
            bg=self.bg_dark,
            fg=self.fg_main,
            insertbackground=self.fg_main,
            bd=0,
        )
        custom_reason.pack(side="left", fill="x", expand=True, ipady=6)

        custom_pts = tk.Entry(
            custom_frame,
            font=("Segoe UI", 10, "bold"),
            width=5,
            bg=self.bg_dark,
            fg=self.red,
            insertbackground=self.fg_main,
            bd=0,
            justify="center",
        )
        custom_pts.insert(0, "15")
        custom_pts.pack(side="left", padx=(6, 0), ipady=6)

        def submit_custom():
            reason = custom_reason.get().strip() or "Custom penalty"
            try:
                val = -abs(int(custom_pts.get()))
                if val == 0:
                    return
            except ValueError:
                messagebox.showerror("Invalid Number", "Enter a whole number.")
                return
            self._record_aura(val, reason)
            modal.destroy()

        tk.Button(
            modal,
            text="Deduct Custom Aura",
            font=("Segoe UI", 10, "bold"),
            bg=self.red,
            fg="#FFFFFF",
            bd=0,
            pady=8,
            cursor="hand2",
            command=submit_custom,
        ).pack(fill="x", padx=18, pady=(10, 14))

    # -------------------- the most basic ass checklist on earth
    def show_checklist_view(self):
        self.current_view = "checklist"
        self.header_label.config(text="CHECKLIST")
        self._clear_content()

        input_frame = tk.Frame(self.content, bg=self.bg_dark)
        input_frame.pack(fill="x", padx=16, pady=(10, 12))

        entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            bg=self.card_bg,
            fg=self.fg_main,
            insertbackground=self.fg_main,
            bd=0,
        )
        entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        entry.focus_set()

        def add_task(event=None):
            text = entry.get().strip()
            if not text:
                return
            with self.conn:
                self.conn.execute("INSERT INTO checklist (text, checked) VALUES (?, 0)", (text,))
            entry.delete(0, "end")
            render_items()

        entry.bind("<Return>", add_task)

        tk.Button(
            input_frame,
            text="+",
            font=("Segoe UI", 13, "bold"),
            bg=self.accent,
            fg="#FFFFFF",
            bd=0,
            width=3,
            cursor="hand2",
            command=add_task,
        ).pack(side="right", ipady=3)

        list_container = tk.Frame(self.content, bg=self.bg_dark)
        list_container.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        canvas = tk.Canvas(list_container, bg=self.bg_dark, highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        items_frame = tk.Frame(canvas, bg=self.bg_dark)

        items_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=items_frame, anchor="nw", width=310)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def toggle_item(item_id: int, current_state: int):
            new_state = 0 if current_state else 1
            with self.conn:
                self.conn.execute(
                    "UPDATE checklist SET checked = ? WHERE id = ?", (new_state, item_id)
                )
            render_items()

        def delete_item(item_id: int):
            with self.conn:
                self.conn.execute("DELETE FROM checklist WHERE id = ?", (item_id,))
            render_items()

        def render_items():
            for w in items_frame.winfo_children():
                w.destroy()

            rows = self.conn.execute(
                "SELECT id, text, checked FROM checklist ORDER BY id ASC"
            ).fetchall()

            if not rows:
                tk.Label(
                    items_frame,
                    text="Nothing on your checklist yet.",
                    font=("Segoe UI", 10),
                    bg=self.bg_dark,
                    fg=self.fg_muted,
                ).pack(pady=30)
                return

            for item_id, text, checked in rows:
                row = tk.Frame(items_frame, bg=self.card_bg)
                row.pack(fill="x", pady=4)

                box_char = "☑" if checked else "☐"
                text_color = self.fg_muted if checked else self.fg_main
                font_style = ("Segoe UI", 10, "overstrike") if checked else ("Segoe UI", 10)

                chk_btn = tk.Button(
                    row,
                    text=box_char,
                    font=("Segoe UI", 13),
                    bg=self.card_bg,
                    fg=self.green if checked else self.fg_main,
                    activebackground=self.card_bg,
                    bd=0,
                    cursor="hand2",
                    command=lambda i=item_id, c=checked: toggle_item(i, c),
                )
                chk_btn.pack(side="left", padx=(8, 4), pady=4)

                lbl = tk.Label(
                    row,
                    text=text,
                    font=font_style,
                    bg=self.card_bg,
                    fg=text_color,
                    anchor="w",
                    wraplength=215,
                    justify="left",
                )
                lbl.pack(side="left", fill="x", expand=True, pady=6)
                lbl.bind("<Button-1>", lambda e, i=item_id, c=checked: toggle_item(i, c))

                del_btn = tk.Button(
                    row,
                    text="✕",
                    font=("Segoe UI", 10),
                    bg=self.card_bg,
                    fg=self.fg_muted,
                    activebackground=self.card_bg,
                    activeforeground=self.red,
                    bd=0,
                    cursor="hand2",
                    command=lambda i=item_id: delete_item(i),
                )
                del_btn.pack(side="right", padx=8)

        render_items()

    # ------------------------- history of great aura gain.... or loss
    def show_log_view(self):
        self.current_view = "log"
        self.header_label.config(text="AURA LOG")
        self._clear_content()

        container = tk.Frame(self.content, bg=self.bg_dark)
        container.pack(fill="both", expand=True, padx=16, pady=(8, 16))

        canvas = tk.Canvas(container, bg=self.bg_dark, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        log_frame = tk.Frame(canvas, bg=self.bg_dark)

        log_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=log_frame, anchor="nw", width=310)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        rows = self.conn.execute(
            "SELECT id, created_at, delta, reason FROM aura_log ORDER BY id DESC"
        ).fetchall()

        if not rows:
            tk.Label(
                log_frame,
                text="No aura events recorded yet.",
                font=("Segoe UI", 10),
                bg=self.bg_dark,
                fg=self.fg_muted,
            ).pack(pady=30)
            return

        for _, created_at, delta, reason in rows:
            card = tk.Frame(log_frame, bg=self.card_bg, padx=10, pady=8)
            card.pack(fill="x", pady=4)

            color = self.green if delta > 0 else self.red
            top_row = tk.Frame(card, bg=self.card_bg)
            top_row.pack(fill="x")

            tk.Label(
                top_row,
                text=f"{delta:+d}",
                font=("Segoe UI", 11, "bold"),
                bg=self.card_bg,
                fg=color,
            ).pack(side="left")

            tk.Label(
                top_row,
                text=created_at,
                font=("Segoe UI", 8),
                bg=self.card_bg,
                fg=self.fg_muted,
            ).pack(side="right")

            tk.Label(
                card,
                text=reason,
                font=("Segoe UI", 10),
                bg=self.card_bg,
                fg=self.fg_main,
                anchor="w",
                wraplength=280,
                justify="left",
            ).pack(fill="x", pady=(2, 0))


if __name__ == "__main__":
    app = AuraApp()
    app.mainloop()