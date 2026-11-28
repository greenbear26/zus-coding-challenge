"""Board state holding the bishop and the rook."""

from chess_game.pieces import Bishop, Rook
from chess_game.position import Position


class Board:
    """An NxN board (default 8x8) with one white bishop and one black rook."""

    def __init__(self, bishop: Bishop, rook: Rook, size: int = 8) -> None:
        self.bishop = bishop
        self.rook = rook
        self.size = size

    def rook_can_capture_bishop(self) -> bool:
        """Return True if the rook can capture the bishop from its current square."""
        return self.rook.can_capture(self.bishop.position)

    def bishop_can_capture_rook(self) -> bool:
        """Return True if the bishop can capture the rook from its current square."""
        return self.bishop.can_capture(self.rook.position)

    def rook_on_bishop_square(self) -> bool:
        """Return True if the rook occupies the bishop's square."""
        return self.rook.position == self.bishop.position

    def __str__(self) -> str:
        """Return an ASCII rendering of the board.

        Rank 8 is printed at the top. 'B' is the bishop, 'R' the rook,
        'X' both on the same square, and '.' an empty square.
        """
        lines = []
        for rank in range(self.size - 1, -1, -1):
            row = []
            for file in range(self.size):
                square = Position(file, rank)
                has_bishop = square == self.bishop.position
                has_rook = square == self.rook.position
                if has_bishop and has_rook:
                    row.append("X")
                elif has_bishop:
                    row.append("B")
                elif has_rook:
                    row.append("R")
                else:
                    row.append(".")
            lines.append(f"{rank + 1} " + " ".join(row))
        files = " ".join(chr(ord("a") + f) for f in range(self.size))
        lines.append(f"  {files}")
        return "\n".join(lines)
