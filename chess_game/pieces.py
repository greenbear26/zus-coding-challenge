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
        self.color = color
        self.position = position

    @abstractmethod
    def can_capture(self, target: Position) -> bool:
        """Return True if this piece can capture a piece standing on `target`."""


class Bishop(Piece):
    """A bishop: captures along diagonals."""

    def can_capture(self, target: Position) -> bool:
        """Return True if `target` is on one of this bishop's diagonals."""
        raise NotImplementedError


class Rook(Piece):
    """A rook: captures along its file or rank."""

    def can_capture(self, target: Position) -> bool:
        """Return True if `target` shares this rook's file or rank."""
        raise NotImplementedError

    def move_up(self, steps: int, board_size: int = 8) -> None:
        """Move the rook `steps` squares up, wrapping from the top rank to the bottom."""
        raise NotImplementedError

    def move_right(self, steps: int, board_size: int = 8) -> None:
        """Move the rook `steps` squares right, wrapping from the right-most file to the left."""
        raise NotImplementedError
