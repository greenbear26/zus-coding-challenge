"""Chess pieces used in the simulation."""

from abc import ABC, abstractmethod
from enum import Enum

from chess_game.position import Position


class Color(Enum):
    """The player owning a piece."""

    WHITE = "white"
    BLACK = "black"


class Piece(ABC):
    """Base class for all chess pieces."""

    def __init__(self, color: Color, position: Position) -> None:
        self._color = color
        self._position = position

    @property
    def color(self) -> Color:
        """The player owning this piece (read-only)."""
        return self._color

    @property
    def position(self) -> Position:
        """The square this piece stands on (read-only; pieces move via their own methods)."""
        return self._position

    @abstractmethod
    def can_capture(self, target: Position) -> bool:
        """Return True if this piece can capture a piece standing on `target`."""


class Bishop(Piece):
    """A bishop: captures along diagonals."""

    def can_capture(self, target: Position) -> bool:
        """Return True if `target` is on one of this bishop's diagonals."""
        d_file = abs(target.file - self._position.file)
        d_rank = abs(target.rank - self._position.rank)
        return d_file == d_rank and d_file != 0


class Rook(Piece):
    """A rook: captures along its file or rank."""

    def can_capture(self, target: Position) -> bool:
        """Return True if `target` shares this rook's file or rank."""
        if target == self._position:
            return False
        return target.file == self._position.file or target.rank == self._position.rank

    def move_up(self, steps: int, board_size: int = 8) -> None:
        """Move the rook `steps` squares up, wrapping from the top rank to the bottom."""
        self._position = self._position.shifted(0, steps, board_size)

    def move_right(self, steps: int, board_size: int = 8) -> None:
        """Move the rook `steps` squares right, wrapping from the right-most file to the left."""
        self._position = self._position.shifted(steps, 0, board_size)
