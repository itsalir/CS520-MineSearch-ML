from __future__ import annotations

import random


class HeuristicAgent:
    def select_action(
        self,
        state: list[list[int]],
        valid_actions: list[tuple[int, int]],
    ) -> tuple[int, int]:
        if not valid_actions:
            raise ValueError("No valid actions available for HeuristicAgent.")

        size = len(state)
        unknown_set = set(valid_actions)
        risk_by_cell: dict[tuple[int, int], float] = {}

        for row, col in valid_actions:
            local_risks: list[float] = []
            for nr, nc in self._neighbors(row, col, size):
                neighbor_value = state[nr][nc]
                if neighbor_value < 0:
                    continue

                unknown_neighbors = [
                    (ur, uc)
                    for ur, uc in self._neighbors(nr, nc, size)
                    if (ur, uc) in unknown_set
                ]
                k = len(unknown_neighbors)
                if k == 0 or (row, col) not in unknown_neighbors:
                    continue

                local_risks.append(neighbor_value / k)

            if local_risks:
                risk_by_cell[(row, col)] = max(local_risks)

        if not risk_by_cell:
            return random.choice(valid_actions)

        min_risk = min(risk_by_cell.values())
        best_actions = [cell for cell, risk in risk_by_cell.items() if risk == min_risk]
        return random.choice(best_actions)

    @staticmethod
    def _neighbors(row: int, col: int, size: int) -> list[tuple[int, int]]:
        cells: list[tuple[int, int]] = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < size and 0 <= nc < size:
                    cells.append((nr, nc))
        return cells
