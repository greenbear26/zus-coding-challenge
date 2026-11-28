"""Unit tests for chess_game.randomizer."""

import random

from chess_game.randomizer import Coin, CoinSide, Dice

TRIALS = 2000


class TestCoin:
    def test_toss_returns_coin_side(self):
        assert isinstance(Coin().toss(), CoinSide)

    def test_both_sides_occur(self):
        coin = Coin(random.Random(0))
        results = {coin.toss() for _ in range(TRIALS)}
        assert results == {CoinSide.HEADS, CoinSide.TAILS}

    def test_same_seed_gives_same_sequence(self):
        a = Coin(random.Random(42))
        b = Coin(random.Random(42))
        assert [a.toss() for _ in range(50)] == [b.toss() for _ in range(50)]

    def test_default_rng_created(self):
        assert isinstance(Coin().rng, random.Random)


class TestDice:
    def test_defaults(self):
        dice = Dice()
        assert dice.count == 2
        assert dice.sides == 6

    def test_roll_returns_int(self):
        assert isinstance(Dice().roll(), int)

    def test_two_d6_sum_within_range(self):
        dice = Dice(rng=random.Random(1))
        assert all(2 <= dice.roll() <= 12 for _ in range(TRIALS))

    def test_two_d6_hits_every_sum(self):
        dice = Dice(rng=random.Random(1))
        assert {dice.roll() for _ in range(TRIALS)} == set(range(2, 13))

    def test_custom_dice(self):
        dice = Dice(count=3, sides=4, rng=random.Random(2))
        assert {dice.roll() for _ in range(TRIALS)} == set(range(3, 13))

    def test_same_seed_gives_same_sequence(self):
        a = Dice(rng=random.Random(7))
        b = Dice(rng=random.Random(7))
        assert [a.roll() for _ in range(50)] == [b.roll() for _ in range(50)]
