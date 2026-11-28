"""A single square on the chess board."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    """An immutable board square using zero-based indices.

    Attributes:
        file: Column index, 0-7 (maps to 'a'-'h').
        rank: Row index, 0-7 (maps to '1'-'8').
    """

    file: int
    rank: int

    @classmethod
    def from_notation(cls, notation: str) -> "Position":
        """Parse algebraic notation (e.g. "c3") into a Position.

        Raises:
            ValueError: If the notation is not a valid square.
        """
        raise NotImplementedError

    def to_notation(self) -> str:
        """Return the algebraic notation for this square (e.g. "c3")."""
        raise NotImplementedError

    def shifted(self, d_file: int, d_rank: int, board_size: int = 8) -> "Position":
        """Return a new Position offset by (d_file, d_rank), wrapping around the board."""
        raise NotImplementedError
