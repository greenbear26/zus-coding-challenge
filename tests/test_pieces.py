"""Unit tests for chess_game.pieces."""

import pytest

from chess_game.pieces import Bishop, Color, Piece, Rook
from chess_game.position import Position


def sq(notation: str) -> Position:
    return Position.from_notation(notation)


def test_piece_is_abstract():
    with pytest.raises(TypeError):
        Piece(Color.WHITE, sq("a1"))


def test_piece_stores_color_and_position():
    bishop = Bishop(Color.WHITE, sq("c3"))
    assert bishop.color is Color.WHITE
    assert bishop.position == sq("c3")


def test_piece_color_and_position_are_read_only():
    rook = Rook(Color.BLACK, sq("h1"))
    with pytest.raises(AttributeError):
        rook.position = sq("a1")
    with pytest.raises(AttributeError):
        rook.color = Color.WHITE


class TestBishopCanCapture:
    @pytest.fixture
    def bishop(self):
        return Bishop(Color.WHITE, sq("c3"))

    @pytest.mark.parametrize(
        "target",
        [
            "d4", "h8",  # top-right
            "b4", "a5",  # top-left
            "d2", "e1",  # bottom-right
            "b2", "a1",  # bottom-left
        ],
    )
    def test_diagonal_squares(self, bishop, target):
        assert bishop.can_capture(sq(target))

    @pytest.mark.parametrize("target", ["c5", "f3", "e6", "h1", "d5", "a2"])
    def test_non_diagonal_squares(self, bishop, target):
        assert not bishop.can_capture(sq(target))

    def test_own_square(self, bishop):
        assert not bishop.can_capture(sq("c3"))


class TestRookCanCapture:
    @pytest.fixture
    def rook(self):
        return Rook(Color.BLACK, sq("f6"))

    @pytest.mark.parametrize("target", ["f1", "f8", "a6", "h6"])
    def test_same_file_or_rank(self, rook, target):
        assert rook.can_capture(sq(target))

    @pytest.mark.parametrize("target", ["c3", "e5", "g7", "a1"])
    def test_other_squares(self, rook, target):
        assert not rook.can_capture(sq(target))

    def test_own_square(self, rook):
        assert not rook.can_capture(sq("f6"))


class TestRookMovement:
    def test_move_up(self):
        rook = Rook(Color.BLACK, sq("h1"))
        rook.move_up(5)
        assert rook.position == sq("h6")

    def test_move_up_wraps_to_bottom(self):
        rook = Rook(Color.BLACK, sq("h1"))
        rook.move_up(9)  # 1 + 9 = rank 10 -> wraps to rank 2
        assert rook.position == sq("h2")

    def test_move_right(self):
        rook = Rook(Color.BLACK, sq("a1"))
        rook.move_right(3)
        assert rook.position == sq("d1")

    def test_move_right_wraps_to_left(self):
        rook = Rook(Color.BLACK, sq("h1"))
        rook.move_right(2)  # h -> a -> b
        assert rook.position == sq("b1")

    @pytest.mark.parametrize("move", ["move_up", "move_right"])
    def test_moving_eight_returns_to_start(self, move):
        rook = Rook(Color.BLACK, sq("e4"))
        getattr(rook, move)(8)
        assert rook.position == sq("e4")

    def test_move_up_keeps_file(self):
        rook = Rook(Color.BLACK, sq("c2"))
        rook.move_up(12)
        assert rook.position.file == sq("c2").file

    def test_move_right_keeps_rank(self):
        rook = Rook(Color.BLACK, sq("c2"))
        rook.move_right(12)
        assert rook.position.rank == sq("c2").rank
