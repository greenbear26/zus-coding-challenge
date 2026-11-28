"""Board state holding the bishop and the rook."""

from chess_game.pieces import Bishop, Rook
from chess_game.position import Position


class Board:
    """An NxN board (default 8x8) with one white bishop and one black rook."""

    def __init__(self, bishop: Bishop, rook: Rook, size: int = 8) -> None:
        self._bishop = bishop
        self._rook = rook
        self._size = size

    @property
    def bishop_position(self) -> Position:
        """The bishop's current square (read-only)."""
        return self._bishop.position

    @property
    def rook_position(self) -> Position:
        """The rook's current square (read-only)."""
        return self._rook.position

    def move_rook_up(self, steps: int) -> None:
        """Move the rook `steps` squares up, wrapping around this board."""
        self._rook.move_up(steps, self._size)

    def move_rook_right(self, steps: int) -> None:
        """Move the rook `steps` squares right, wrapping around this board."""
        self._rook.move_right(steps, self._size)

    def rook_can_capture_bishop(self) -> bool:
        """Return True if the rook can capture the bishop from its current square."""
        return self._rook.can_capture(self._bishop.position)

    def bishop_can_capture_rook(self) -> bool:
        """Return True if the bishop can capture the rook from its current square."""
        return self._bishop.can_capture(self._rook.position)

    def rook_on_bishop_square(self) -> bool:
        """Return True if the rook occupies the bishop's square."""
        return self._rook.position == self._bishop.position

    def __str__(self) -> str:
        """Return an ASCII rendering of the board.

        Rank 8 is printed at the top. 'B' is the bishop, 'R' the rook,
        'X' both on the same square, and '.' an empty square.
        """
        lines = []
        for rank in range(self._size - 1, -1, -1):
            row = []
            for file in range(self._size):
                square = Position(file, rank)
                has_bishop = square == self._bishop.position
                has_rook = square == self._rook.position
                if has_bishop and has_rook:
                    row.append("X")
                elif has_bishop:
                    row.append("B")
                elif has_rook:
                    row.append("R")
                else:
                    row.append(".")
            lines.append(f"{rank + 1} " + " ".join(row))
        files = " ".join(chr(ord("a") + f) for f in range(self._size))
        lines.append(f"  {files}")
        return "\n".join(lines)
