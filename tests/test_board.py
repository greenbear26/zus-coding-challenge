"""Unit tests for chess_game.board."""

import pytest

from chess_game.board import Board
from chess_game.pieces import Bishop, Color, Rook
from chess_game.position import Position


def make_board(bishop_sq: str, rook_sq: str) -> Board:
    bishop = Bishop(Color.WHITE, Position.from_notation(bishop_sq))
    rook = Rook(Color.BLACK, Position.from_notation(rook_sq))
    return Board(bishop, rook)


def test_board_exposes_piece_positions():
    board = make_board("c3", "h1")
    assert board.bishop_position == Position.from_notation("c3")
    assert board.rook_position == Position.from_notation("h1")


def test_piece_positions_are_read_only():
    board = make_board("c3", "h1")
    with pytest.raises(AttributeError):
        board.rook_position = Position.from_notation("a1")
    with pytest.raises(AttributeError):
        board.bishop_position = Position.from_notation("a1")


def test_default_size_is_eight():
    lines = str(make_board("c3", "h1")).splitlines()
    assert len(lines) == 9  # 8 ranks + file labels


class TestRookCanCaptureBishop:
    @pytest.mark.parametrize("rook_sq", ["c8", "c1", "a3", "h3"])
    def test_rook_on_same_file_or_rank(self, rook_sq):
        assert make_board("c3", rook_sq).rook_can_capture_bishop()

    @pytest.mark.parametrize("rook_sq", ["h1", "f6", "d4"])
    def test_rook_elsewhere(self, rook_sq):
        assert not make_board("c3", rook_sq).rook_can_capture_bishop()


class TestBishopCanCaptureRook:
    @pytest.mark.parametrize("rook_sq", ["f6", "a1", "a5", "e1", "h8"])
    def test_rook_on_bishop_diagonal(self, rook_sq):
        assert make_board("c3", rook_sq).bishop_can_capture_rook()

    @pytest.mark.parametrize("rook_sq", ["h1", "c8", "a3", "d5"])
    def test_rook_off_diagonal(self, rook_sq):
        assert not make_board("c3", rook_sq).bishop_can_capture_rook()


def test_challenge_figure_position():
    # The challenge's example: bishop on c3, rook on f6 (shared diagonal).
    board = make_board("c3", "f6")
    assert board.bishop_can_capture_rook()
    assert not board.rook_can_capture_bishop()


def test_starting_position_neither_can_capture():
    board = make_board("c3", "h1")
    assert not board.bishop_can_capture_rook()
    assert not board.rook_can_capture_bishop()


class TestRookOnBishopSquare:
    def test_same_square(self):
        board = make_board("c3", "c3")
        assert board.rook_on_bishop_square()
        # Sharing a square is not a "capture along a path" for either piece.
        assert not board.bishop_can_capture_rook()
        assert not board.rook_can_capture_bishop()

    def test_different_square(self):
        assert not make_board("c3", "h1").rook_on_bishop_square()


def test_board_reflects_rook_moves():
    board = make_board("c3", "h1")
    board.move_rook_up(5)  # h1 -> h6
    board.move_rook_right(3)  # h6 -> c6 (wraps)
    assert board.rook_position == Position.from_notation("c6")
    assert board.rook_can_capture_bishop()


def test_rook_moves_wrap_using_board_size():
    bishop = Bishop(Color.WHITE, Position(0, 0))
    rook = Rook(Color.BLACK, Position(3, 3))
    board = Board(bishop, rook, size=4)
    board.move_rook_right(1)  # file 3 -> 0 on a 4x4 board
    board.move_rook_up(2)  # rank 3 -> 1 on a 4x4 board
    assert board.rook_position == Position(0, 1)


class TestStr:
    def test_starting_position_rendering(self):
        expected = "\n".join(
            [
                "8 . . . . . . . .",
                "7 . . . . . . . .",
                "6 . . . . . . . .",
                "5 . . . . . . . .",
                "4 . . . . . . . .",
                "3 . . B . . . . .",
                "2 . . . . . . . .",
                "1 . . . . . . . R",
                "  a b c d e f g h",
            ]
        )
        assert str(make_board("c3", "h1")) == expected

    def test_shared_square_rendering(self):
        rendered = str(make_board("c3", "c3"))
        assert "3 . . X . . . . ." in rendered
        assert "B" not in rendered and "R" not in rendered
