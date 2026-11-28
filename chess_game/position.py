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
        if not isinstance(notation, str) or len(notation) != 2:
            raise ValueError(f"Invalid square notation: {notation!r}")

        file_char, rank_char = notation[0].lower(), notation[1]
        if not ("a" <= file_char <= "h") or not ("1" <= rank_char <= "8"):
            raise ValueError(f"Invalid square notation: {notation!r}")

        return cls(file=ord(file_char) - ord("a"), rank=int(rank_char) - 1)

    def to_notation(self) -> str:
        """Return the algebraic notation for this square (e.g. "c3")."""
        return f"{chr(ord('a') + self.file)}{self.rank + 1}"

    def shifted(self, d_file: int, d_rank: int, board_size: int = 8) -> "Position":
        """Return a new Position offset by (d_file, d_rank), wrapping around the board."""
        return Position(
            file=(self.file + d_file) % board_size,
            rank=(self.rank + d_rank) % board_size,
        )
