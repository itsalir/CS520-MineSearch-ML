from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import random


UNKNOWN = -1
MINE = -9


@dataclass(frozen=True)
class RevealResult:
    revealed_cells: set[tuple[int, int]]
    hit_mine: bool


class Board:
    def __init__(self, size: int = 4, mines: int = 4, seed: int | None = None) -> None:
        total_cells = size * size
        if size <= 0:
            raise ValueError("Board size must be positive.")
        if mines <= 0 or mines >= total_cells:
            raise ValueError("Mines must be between 1 and size*size - 1.")

        self.size = size
        self.mines = mines
        self._rng = random.Random(seed)

        self.mine_map = [[False for _ in range(size)] for _ in range(size)]
        self.value_map = [[0 for _ in range(size)] for _ in range(size)]
        self.revealed = [[False for _ in range(size)] for _ in range(size)]
        self.ai_view = [[UNKNOWN for _ in range(size)] for _ in range(size)]

        self._place_mines()
        self._compute_numbers()

    def _place_mines(self) -> None:
        positions = self._rng.sample(range(self.size * self.size), self.mines)
        for pos in positions:
            row, col = divmod(pos, self.size)
            self.mine_map[row][col] = True
            self.value_map[row][col] = MINE

    def _compute_numbers(self) -> None:
        for row in range(self.size):
            for col in range(self.size):
                if self.mine_map[row][col]:
                    continue
                self.value_map[row][col] = self.count_adjacent_mines(row, col)

    def neighbors(self, row: int, col: int) -> list[tuple[int, int]]:
        cells: list[tuple[int, int]] = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    cells.append((nr, nc))
        return cells

    def count_adjacent_mines(self, row: int, col: int) -> int:
        return sum(1 for nr, nc in self.neighbors(row, col) if self.mine_map[nr][nc])

    def reveal(self, row: int, col: int) -> RevealResult:
        if self.revealed[row][col]:
            return RevealResult(set(), False)

        if self.mine_map[row][col]:
            self.revealed[row][col] = True
            self.ai_view[row][col] = MINE
            return RevealResult({(row, col)}, True)

        revealed_cells = self._flood_reveal(row, col)
        return RevealResult(revealed_cells, False)

    def _flood_reveal(self, start_row: int, start_col: int) -> set[tuple[int, int]]:
        opened: set[tuple[int, int]] = set()
        queue: deque[tuple[int, int]] = deque([(start_row, start_col)])

        while queue:
            row, col = queue.popleft()
            if self.revealed[row][col]:
                continue
            if self.mine_map[row][col]:
                continue

            self.revealed[row][col] = True
            value = int(self.value_map[row][col])
            self.ai_view[row][col] = value
            opened.add((row, col))

            if value == 0:
                for nr, nc in self.neighbors(row, col):
                    if not self.revealed[nr][nc] and not self.mine_map[nr][nc]:
                        queue.append((nr, nc))

        return opened

    def all_safe_cells_revealed(self) -> bool:
        for row in range(self.size):
            for col in range(self.size):
                if not self.mine_map[row][col] and not self.revealed[row][col]:
                    return False
        return True
