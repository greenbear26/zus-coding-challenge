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
        self.board = board
        self.coin = coin
        self.dice = dice
        self.max_rounds = max_rounds
        self.output = output

    def play_round(self, round_number: int) -> RoundResult:
        """Toss, roll, move the rook, evaluate the landing square, then record and print."""
        raise NotImplementedError

    def play(self) -> GameResult:
        """Play rounds until the game ends or `max_rounds` is reached; print and return the result."""
        raise NotImplementedError
