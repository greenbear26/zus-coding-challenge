"""Unit tests for chess_game.position."""

import pytest

from chess_game.position import Position


class TestFromNotation:
    @pytest.mark.parametrize(
        "notation, expected",
        [
            ("a1", Position(0, 0)),
            ("c3", Position(2, 2)),
            ("f6", Position(5, 5)),
            ("h1", Position(7, 0)),
            ("h8", Position(7, 7)),
            ("C3", Position(2, 2)),  # upper-case file is accepted
        ],
    )
    def test_valid(self, notation, expected):
        assert Position.from_notation(notation) == expected

    @pytest.mark.parametrize("notation", ["", "a", "i1", "a0", "a9", "11", "aa", "c33"])
    def test_invalid_raises(self, notation):
        with pytest.raises(ValueError):
            Position.from_notation(notation)


class TestToNotation:
    @pytest.mark.parametrize(
        "position, expected",
        [(Position(0, 0), "a1"), (Position(2, 2), "c3"), (Position(7, 7), "h8")],
    )
    def test_to_notation(self, position, expected):
        assert position.to_notation() == expected

    @pytest.mark.parametrize("notation", [f"{f}{r}" for f in "abcdefgh" for r in "12345678"])
    def test_round_trip_all_squares(self, notation):
        assert Position.from_notation(notation).to_notation() == notation


class TestShifted:
    def test_simple_shift(self):
        assert Position(2, 2).shifted(1, 3) == Position(3, 5)

    def test_returns_new_object_and_original_unchanged(self):
        original = Position(2, 2)
        result = original.shifted(1, 1)
        assert original == Position(2, 2)
        assert result is not original

    def test_wraps_right_edge(self):
        # h1 moved right 1 -> a1
        assert Position(7, 0).shifted(1, 0) == Position(0, 0)

    def test_wraps_top_edge(self):
        # a8 moved up 1 -> a1
        assert Position(0, 7).shifted(0, 1) == Position(0, 0)

    def test_full_lap_returns_to_same_square(self):
        assert Position(3, 4).shifted(8, 8) == Position(3, 4)

    def test_max_dice_roll_wraps(self):
        # h1 moved right 12 -> 12 % 8 = 4 past h -> d1
        assert Position(7, 0).shifted(12, 0) == Position(3, 0)

    def test_custom_board_size(self):
        assert Position(3, 3).shifted(1, 1, board_size=4) == Position(0, 0)


def test_position_is_immutable():
    with pytest.raises(AttributeError):
        Position(0, 0).file = 3
