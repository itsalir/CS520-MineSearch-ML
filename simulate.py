from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from agents.bayesian_agent import BayesianAgent
from agents.heuristic_agent import HeuristicAgent
from agents.random_agent import RandomAgent

from minesweeper.engine import GameEngine


class Agent(Protocol):
    def select_action(
        self,
        state: list[list[int]],
        valid_actions: list[tuple[int, int]],
    ) -> tuple[int, int]: ...


@dataclass(frozen=True)
class EvaluationResult:
    name: str
    played: int
    wins: int
    losses: int

    @property
    def win_rate(self) -> float:
        return (self.wins / self.played) * 100


def play_one_game(env: GameEngine, agent: Agent) -> str:
    state = env.reset()
    done = False
    last_status = "lost"

    while not done:
        actions = env.valid_actions()
        if not actions:
            break
        row, col = agent.select_action(state, actions)
        step_result = env.step(row, col)
        state = step_result.state
        done = step_result.done
        last_status = step_result.status

    return "won" if last_status == "won" else "lost"


def evaluate_agent(
    name: str,
    agent: Agent,
    total_games: int,
    size: int,
    mines: int,
    seed: int,
) -> EvaluationResult:
    env = GameEngine(size=size, mines=mines, seed=seed)
    wins = 0
    losses = 0

    for _ in range(total_games):
        outcome = play_one_game(env, agent)
        if outcome == "won":
            wins += 1
        else:
            losses += 1

    return EvaluationResult(name=name, played=total_games, wins=wins, losses=losses)


def print_result(result: EvaluationResult) -> None:
    print(f"Agent:  {result.name}")
    print(f"Played: {result.played}")
    print(f"Wins:   {result.wins}")
    print(f"Losses: {result.losses}")
    print(f"WinRate:{result.win_rate:7.2f}%")
    print("-" * 24)


def run_many_games(total_games: int = 1000, size: int = 9, mines: int = 10) -> None:
    seed = 2026
    random_result = evaluate_agent("RandomAgent", RandomAgent(), total_games, size, mines, seed)
    heuristic_result = evaluate_agent("HeuristicAgent", HeuristicAgent(), total_games, size, mines, seed)
    bayesian_result = evaluate_agent(
        "BayesianAgent",
        BayesianAgent(total_mines=mines),
        total_games,
        size,
        mines,
        seed,
    )

    print(f"Board: {size}x{size} | Mines: {mines}")
    print("-" * 24)
    print_result(random_result)
    print_result(heuristic_result)
    print_result(bayesian_result)

    print("Status: OK (no runtime errors)")


if __name__ == "__main__":
    run_many_games(total_games=1000, size=9, mines=10)
