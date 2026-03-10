from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from .engine import GameEngine


class MinesweeperUI(tk.Tk):
    def __init__(self, size: int = 4, mines: int = 4) -> None:
        super().__init__()
        self.title("Minesweeper 4x4")
        self.resizable(False, False)

        self.size = size
        self.mines = mines
        self.engine = GameEngine(size=size, mines=mines)
        self.buttons: dict[tuple[int, int], tk.Button] = {}

        self._build_layout()
        self._show_window_on_top()

    def _show_window_on_top(self) -> None:
        # Force the window to become visible/front-most once at startup.
        self.update_idletasks()
        self.deiconify()
        self.lift()
        self.focus_force()
        self.attributes("-topmost", True)
        self.after(250, lambda: self.attributes("-topmost", False))

    def _build_layout(self) -> None:
        top = tk.Frame(self, padx=10, pady=10)
        top.grid(row=0, column=0)

        self.status_label = tk.Label(top, text=f"Board: {self.size}x{self.size} | Mines: {self.mines}")
        self.status_label.grid(row=0, column=0, columnspan=self.size, pady=(0, 8))

        for row in range(self.size):
            for col in range(self.size):
                btn = tk.Button(
                    top,
                    text="",
                    width=4,
                    height=2,
                    font=("Arial", 14, "bold"),
                    command=lambda r=row, c=col: self._on_click(r, c),
                )
                btn.grid(row=row + 1, column=col, padx=2, pady=2)
                self.buttons[(row, col)] = btn

        restart_btn = tk.Button(top, text="Restart", command=self._restart)
        restart_btn.grid(row=self.size + 2, column=0, columnspan=self.size, sticky="ew", pady=(8, 0))

    def _on_click(self, row: int, col: int) -> None:
        result = self.engine.click(row, col)
        self._refresh_from_ai_view()

        if result.status == "lost":
            self._reveal_mines()
            self._disable_all()
            messagebox.showinfo("Game Over", "You lost! You clicked on a mine.")
        elif result.status == "won":
            self._disable_all()
            messagebox.showinfo("Win", "You won! All safe cells are revealed.")

    def _refresh_from_ai_view(self) -> None:
        for row in range(self.size):
            for col in range(self.size):
                value_text = self.engine.get_cell_text(row, col)
                btn = self.buttons[(row, col)]
                if value_text != "":
                    btn.config(text=value_text, state="disabled", relief=tk.SUNKEN)

    def _reveal_mines(self) -> None:
        for row in range(self.size):
            for col in range(self.size):
                btn = self.buttons[(row, col)]
                text = self.engine.get_cell_text(row, col, reveal_all=True)
                if text == "*":
                    btn.config(text="*", bg="#ff8a80", relief=tk.SUNKEN)

    def _disable_all(self) -> None:
        for button in self.buttons.values():
            button.config(state="disabled")

    def _restart(self) -> None:
        self.engine.reset()
        for button in self.buttons.values():
            button.config(text="", state="normal", bg="SystemButtonFace", relief=tk.RAISED)


def main() -> None:
    print("Launching Minesweeper UI...", flush=True)
    app = MinesweeperUI(size=4, mines=4)
    print("UI is running. If you do not see it, check other Spaces/Desktops.", flush=True)
    app.mainloop()


if __name__ == "__main__":
    main()
