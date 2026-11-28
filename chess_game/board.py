"""Board state holding the bishop and the rook."""

from chess_game.pieces import Bishop, Rook


class Board:
    """An NxN board (default 8x8) with one white bishop and one black rook."""

    def __init__(self, bishop: Bishop, rook: Rook, size: int = 8) -> None:
        self.bishop = bishop
        self.rook = rook
        self.size = size

    def rook_can_capture_bishop(self) -> bool:
        """Return True if the rook can capture the bishop from its current square."""
        raise NotImplementedError

    def bishop_can_capture_rook(self) -> bool:
        """Return True if the bishop can capture the rook from its current square."""
        raise NotImplementedError

    def rook_on_bishop_square(self) -> bool:
        """Return True if the rook occupies the bishop's square."""
        raise NotImplementedError

    def __str__(self) -> str:
        """Return an ASCII rendering of the board."""
        raise NotImplementedError
