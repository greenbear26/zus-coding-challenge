"""Sources of randomness: a coin and a set of dice.

Each accepts an optional `random.Random` so tests can use a seeded generator.
"""

import random
from enum import Enum


class CoinSide(Enum):
    """The result of a coin toss."""

    HEADS = "heads"
    TAILS = "tails"


class Coin:
    """A fair two-sided coin."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng if rng is not None else random.Random()

    def toss(self) -> CoinSide:
        """Toss the coin and return HEADS or TAILS."""
        return self.rng.choice([CoinSide.HEADS, CoinSide.TAILS])


class Dice:
    """A set of `count` dice, each with `sides` faces."""

    def __init__(self, count: int = 2, sides: int = 6, rng: random.Random | None = None) -> None:
        self.count = count
        self.sides = sides
        self.rng = rng if rng is not None else random.Random()

    def roll(self) -> int:
        """Roll all dice and return the sum of their faces."""
        return sum(self.rng.randint(1, self.sides) for _ in range(self.count))
