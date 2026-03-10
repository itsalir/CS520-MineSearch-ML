from __future__ import annotations

import random


class RandomAgent:
    def select_action(
        self,
        state: list[list[int]],
        valid_actions: list[tuple[int, int]],
    ) -> tuple[int, int]:
        del state  # Random agent ignores state and samples uniformly.
        if not valid_actions:
            raise ValueError("No valid actions available for RandomAgent.")
        return random.choice(valid_actions)
