"""Unit tests for chess_game.game."""

import random

import pytest

from chess_game.board import Board
from chess_game.game import Direction, Game, Outcome
from chess_game.pieces import Bishop, Color, Rook
from chess_game.position import Position
from chess_game.randomizer import Coin, CoinSide, Dice

H, T = CoinSide.HEADS, CoinSide.TAILS


class FakeCoin:
    """Returns a scripted sequence of coin sides."""

    def __init__(self, sides):
        self._sides = iter(sides)

    def toss(self):
        return next(self._sides)


class FakeDice:
    """Returns a scripted sequence of dice sums."""

    def __init__(self, sums):
        self._sums = iter(sums)

    def roll(self):
        return next(self._sums)


def make_game(coins, sums, rook_sq="h1", bishop_sq="c3", max_rounds=15):
    board = Board(
        Bishop(Color.WHITE, Position.from_notation(bishop_sq)),
        Rook(Color.BLACK, Position.from_notation(rook_sq)),
    )
    lines: list[str] = []
    game = Game(board, FakeCoin(coins), FakeDice(sums), max_rounds=max_rounds, output=lines.append)
    return game, lines


class TestPlayRound:
    def test_heads_moves_up(self):
        game, _ = make_game([H], [5])
        result = game.play_round(1)
        assert result.coin is H
        assert result.direction is Direction.UP
        assert result.start == Position.from_notation("h1")
        assert result.end == Position.from_notation("h6")
        assert game.board.rook.position == Position.from_notation("h6")

    def test_tails_moves_right_with_wrap(self):
        game, _ = make_game([T], [7])
        result = game.play_round(1)
        assert result.direction is Direction.RIGHT
        assert result.end == Position.from_notation("g1")  # h + 7 wraps to g
        assert result.steps == 7

    def test_survived_outcome(self):
        game, _ = make_game([H], [2])  # h1 -> h3, not on c3's diagonals
        assert game.play_round(1).outcome is Outcome.ROUND_SURVIVED

    def test_captured_by_bishop_outcome(self):
        game, _ = make_game([T], [5])  # h1 right 5 wraps to e1, on c3's diagonal
        assert game.play_round(1).outcome is Outcome.ROOK_CAPTURED_BY_BISHOP

    def test_rook_lands_on_bishop_outcome(self):
        game, _ = make_game([H], [2], rook_sq="c1")  # c1 -> c3
        assert game.play_round(1).outcome is Outcome.ROOK_CAPTURED_BISHOP

    def test_round_line_is_printed(self):
        game, lines = make_game([T], [7])
        game.play_round(1)
        assert lines == ["Round  1: Coin=TAILS -> RIGHT | Dice sum=7  | h1 -> g1 | survived"]


class TestPlay:
    def test_rook_survives_all_rounds(self):
        # Moving up 8 is a full lap, so the rook stays safe on h1 every round.
        game, lines = make_game([H] * 15, [8] * 15)
        result = game.play()
        assert result.winner is Color.BLACK
        assert result.reason is None
        assert len(result.rounds) == 15
        assert lines[-1] == "Result: Black (rook) wins - survived all 15 rounds."

    def test_bishop_wins_and_game_stops_early(self):
        # Round 1: h1 up 2 -> h3 (safe). Round 2: h3 right 6 -> f3 (safe, same rank as bishop).
        # Round 3: f3 up 3 -> f6 (on c3's diagonal) -> bishop wins.
        game, lines = make_game([H, T, H], [2, 6, 3])
        result = game.play()
        assert result.winner is Color.WHITE
        assert result.reason is Outcome.ROOK_CAPTURED_BY_BISHOP
        assert len(result.rounds) == 3
        assert result.rounds[-1].end == Position.from_notation("f6")
        assert lines[-1] == "Result: White (bishop) wins in round 3."

    def test_rook_landing_on_bishop_is_instant_rook_win(self):
        # h1 right 3 -> c1 (safe), then up 2 -> c3 (bishop's square).
        game, lines = make_game([T, H], [3, 2])
        result = game.play()
        assert result.winner is Color.BLACK
        assert result.reason is Outcome.ROOK_CAPTURED_BISHOP
        assert len(result.rounds) == 2
        assert lines[-2] == "*** The rook landed on c3 and captured the bishop! ***"
        assert lines[-1] == "Result: Black (rook) wins in round 2."

    def test_output_has_start_line_and_one_line_per_round(self):
        game, lines = make_game([H] * 15, [8] * 15)
        game.play()
        assert lines[0] == "Start: bishop on c3, rook on h1"
        assert sum(line.startswith("Round") for line in lines) == 15

    def test_respects_max_rounds(self):
        game, _ = make_game([H] * 3, [8] * 3, max_rounds=3)
        assert len(game.play().rounds) == 3


@pytest.mark.parametrize("seed", range(50))
def test_random_games_are_consistent(seed):
    """With real Coin/Dice, every game ends consistently with its last round."""
    board = Board(
        Bishop(Color.WHITE, Position.from_notation("c3")),
        Rook(Color.BLACK, Position.from_notation("h1")),
    )
    rng = random.Random(seed)
    game = Game(board, Coin(rng), Dice(rng=rng), output=lambda _: None)
    result = game.play()

    assert 1 <= len(result.rounds) <= 15
    assert all(2 <= r.steps <= 12 for r in result.rounds)
    assert all(r.outcome is Outcome.ROUND_SURVIVED for r in result.rounds[:-1])
    last = result.rounds[-1].outcome
    if result.winner is Color.WHITE:
        assert last is Outcome.ROOK_CAPTURED_BY_BISHOP
    elif result.reason is Outcome.ROOK_CAPTURED_BISHOP:
        assert last is Outcome.ROOK_CAPTURED_BISHOP
    else:
        assert len(result.rounds) == 15 and last is Outcome.ROUND_SURVIVED
