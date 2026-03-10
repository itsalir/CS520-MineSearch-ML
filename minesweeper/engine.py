from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Literal

from .board import Board, MINE, UNKNOWN


GameStatus = Literal["continue", "won", "lost"]


@dataclass(frozen=True)
class MoveResult:
    status: GameStatus
    revealed_cells: set[tuple[int, int]]
    message: str


@dataclass(frozen=True)
class StepResult:
    state: list[list[int]]
    reward: int
    done: bool
    status: GameStatus
    info: str


class GameEngine:
    def __init__(self, size: int = 4, mines: int = 4, seed: int | None = None) -> None:
        self.size = size
        self.mines = mines
        self.seed = seed
        self._seed_rng = random.Random(seed)
        self.board = Board(size=size, mines=mines, seed=self._next_board_seed())
        self.game_over = False
        self.won = False

    def _next_board_seed(self) -> int:
        return self._seed_rng.randrange(10**12)

    def reset(self) -> list[list[int]]:
        self.board = Board(size=self.size, mines=self.mines, seed=self._next_board_seed())
        self.game_over = False
        self.won = False
        return self.get_visible_board()

    def valid_actions(self) -> list[tuple[int, int]]:
        if self.game_over:
            return []
        actions: list[tuple[int, int]] = []
        for row in range(self.size):
            for col in range(self.size):
                if self.board.ai_view[row][col] == UNKNOWN:
                    actions.append((row, col))
        return actions

    def click(self, row: int, col: int) -> MoveResult:
        if self.game_over:
            return MoveResult("won" if self.won else "lost", set(), "Game is already finished.")

        reveal_result = self.board.reveal(row, col)
        if reveal_result.hit_mine:
            self.game_over = True
            self.won = False
            return MoveResult("lost", reveal_result.revealed_cells, "You hit a mine!")

        if self.board.all_safe_cells_revealed():
            self.game_over = True
            self.won = True
            return MoveResult("won", reveal_result.revealed_cells, "All safe cells are open. You win!")

        return MoveResult("continue", reveal_result.revealed_cells, "Cell opened.")

    def get_visible_board(self) -> list[list[int]]:
        return [row[:] for row in self.board.ai_view]

    def step(self, row: int, col: int) -> StepResult:
        if self.game_over:
            return StepResult(
                state=self.get_visible_board(),
                reward=0,
                done=True,
                status="won" if self.won else "lost",
                info="Game is already finished.",
            )

        if not (0 <= row < self.size and 0 <= col < self.size):
            return StepResult(
                state=self.get_visible_board(),
                reward=-2,
                done=False,
                status="continue",
                info="Invalid action: out of board range.",
            )

        if self.board.ai_view[row][col] != UNKNOWN:
            return StepResult(
                state=self.get_visible_board(),
                reward=-2,
                done=False,
                status="continue",
                info="Invalid action: cell is already revealed.",
            )

        move = self.click(row, col)

        if move.status == "lost":
            reward = -10
            done = True
        elif move.status == "won":
            reward = 10
            done = True
        elif len(move.revealed_cells) == 0:
            reward = -1
            done = False
        else:
            reward = 1
            done = False

        return StepResult(
            state=self.get_visible_board(),
            reward=reward,
            done=done,
            status=move.status,
            info=move.message,
        )

    def get_ai_value(self, row: int, col: int) -> int:
        return int(self.board.ai_view[row][col])

    def get_cell_text(self, row: int, col: int, reveal_all: bool = False) -> str:
        if reveal_all and self.board.mine_map[row][col]:
            return "*"

        value = self.get_ai_value(row, col)
        if value == UNKNOWN:
            return ""
        if value == MINE:
            return "*"
        if value == 0:
            return " "
        return str(value)
