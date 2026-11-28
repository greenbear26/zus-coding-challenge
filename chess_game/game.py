"""Game loop: moves the rook for up to N rounds and decides the winner."""

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from chess_game.board import Board
from chess_game.pieces import Color
from chess_game.position import Position
from chess_game.randomizer import Coin, CoinSide, Dice


class Direction(Enum):
    """Which way the rook moved in a round (used for output)."""

    UP = "up"
    RIGHT = "right"


class Outcome(Enum):
    """The result of a single round."""

    ROUND_SURVIVED = "survived"
    ROOK_CAPTURED_BY_BISHOP = "captured by bishop"
    ROOK_CAPTURED_BISHOP = "captured the bishop"


@dataclass(frozen=True)
class RoundResult:
    """Record of everything that happened in one round."""

    round_number: int
    coin: CoinSide
    direction: Direction
    steps: int
    start: Position
    end: Position
    outcome: Outcome


@dataclass
class GameResult:
    """Final result of the game.

    `reason` is None when the rook simply survived every round.
    """

    winner: Color
    rounds: list[RoundResult] = field(default_factory=list)
    reason: Outcome | None = None


class Game:
    """Runs the rook-survival simulation."""

    def __init__(
        self,
        board: Board,
        coin: Coin,
        dice: Dice,
        max_rounds: int = 15,
        output: Callable[[str], None] = print,
    ) -> None:
        self._board = board
        self._coin = coin
        self._dice = dice
        self._max_rounds = max_rounds
        self._output = output

    def play_round(self, round_number: int) -> RoundResult:
        """Toss, roll, move the rook, evaluate the landing square, then record and print."""
        start = self._board.rook_position

        coin = self._coin.toss()
        steps = self._dice.roll()

        if coin is CoinSide.HEADS:
            direction = Direction.UP
            self._board.move_rook_up(steps)
        else:
            direction = Direction.RIGHT
            self._board.move_rook_right(steps)

        outcome = self._evaluate_landing()
        result = RoundResult(
            round_number=round_number,
            coin=coin,
            direction=direction,
            steps=steps,
            start=start,
            end=self._board.rook_position,
            outcome=outcome,
        )
        self._output(self._format_round(result))
        return result

    def play(self) -> GameResult:
        """Play rounds until the game ends or `max_rounds` is reached; print and return the result."""
        self._output(
            f"Start: bishop on {self._board.bishop_position.to_notation()}, "
            f"rook on {self._board.rook_position.to_notation()}"
        )

        rounds: list[RoundResult] = []
        for round_number in range(1, self._max_rounds + 1):
            result = self.play_round(round_number)
            rounds.append(result)

            if result.outcome is Outcome.ROOK_CAPTURED_BISHOP:
                self._output(
                    f"*** The rook landed on {result.end.to_notation()} "
                    f"and captured the bishop! ***"
                )
                self._output(f"Result: Black (rook) wins in round {round_number}.")
                return GameResult(Color.BLACK, rounds, Outcome.ROOK_CAPTURED_BISHOP)

            if result.outcome is Outcome.ROOK_CAPTURED_BY_BISHOP:
                self._output(f"Result: White (bishop) wins in round {round_number}.")
                return GameResult(Color.WHITE, rounds, Outcome.ROOK_CAPTURED_BY_BISHOP)

        self._output(f"Result: Black (rook) wins - survived all {self._max_rounds} rounds.")
        return GameResult(Color.BLACK, rounds, None)

    def _evaluate_landing(self) -> Outcome:
        """Decide the round's outcome from the rook's landing square.

        Landing on the bishop's square is checked first (instant rook win).
        """
        if self._board.rook_on_bishop_square():
            return Outcome.ROOK_CAPTURED_BISHOP
        if self._board.bishop_can_capture_rook():
            return Outcome.ROOK_CAPTURED_BY_BISHOP
        return Outcome.ROUND_SURVIVED

    @staticmethod
    def _format_round(result: RoundResult) -> str:
        """Format one round as a single output line."""
        return (
            f"Round {result.round_number:>2}: "
            f"Coin={result.coin.name:<5} -> {result.direction.name:<5} | "
            f"Dice sum={result.steps:<2} | "
            f"{result.start.to_notation()} -> {result.end.to_notation()} | "
            f"{result.outcome.value}"
        )
