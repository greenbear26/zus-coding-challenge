# Architecture

This document describes the design of the "Bishop vs. Rook" chess simulation.
It is the reference for all later tasks (scaffolding, implementation, testing).

## Overview

White has a single **bishop**, fixed on **c3**. Black has a single **rook**,
starting on **h1**. The rook moves for up to **15 rounds**:

1. Toss a coin: **heads** → rook moves **up**, **tails** → rook moves **right**.
2. Roll two 6-sided dice: the **sum** (2–12) is the number of squares moved.
3. Movement wraps around the board: past the right-most file → re-enter from
   the left-most file; past the top-most rank → re-enter from the bottom-most rank.
4. After the rook **lands**, check the outcome (see [Game Rules](#game-rules)).

The coin result, dice values, and rook position are recorded and printed every round.

## Project Layout

```
zus-coding-challenge/
├── ARCHITECTURE.md
├── CLAUDE.md
├── main.py                  # Entry point: builds the board and runs the game
├── pyproject.toml
├── chess_game/
│   ├── __init__.py
│   ├── position.py          # Position
│   ├── pieces.py            # Color, Piece (abstract), Bishop, Rook
│   ├── board.py             # Board
│   ├── randomizer.py        # CoinSide, Coin, Dice
│   └── game.py              # Direction, Outcome, RoundResult, GameResult, Game
└── tests/
    ├── __init__.py
    ├── test_position.py
    ├── test_pieces.py
    ├── test_board.py
    ├── test_randomizer.py
    └── test_game.py
```

## Board Representation

- The board is 8×8. Squares are stored internally as **zero-based integers**:
  `file` 0–7 maps to `a`–`h`, `rank` 0–7 maps to `1`–`8`.
- Conversion to and from algebraic notation (e.g. `"c3"`) happens only at the
  edges (input parsing and output printing).
- Because each side has only one piece, there is nothing to block a path, so a
  capture check is a pure geometry check between two positions.

## Classes

**Encapsulation convention:** attributes that should only be used inside their
own class are prefixed with an underscore (e.g. `Board._rook`). When outside
code legitimately needs to *read* one, it is exposed through a read-only
`@property`; state changes go through methods. Immutable value types
(`Position`, `RoundResult`, `GameResult`) keep public fields.

### `Position` — `chess_game/position.py`

An immutable square on the board (`@dataclass(frozen=True)`).

| Member | Description |
|---|---|
| `file: int` | Column index, 0–7 (`a`–`h`). |
| `rank: int` | Row index, 0–7 (`1`–`8`). |
| `from_notation(notation: str) -> Position` (classmethod) | Parses `"c3"` → `Position(2, 2)`. Raises `ValueError` on invalid input. |
| `to_notation() -> str` | `Position(2, 2)` → `"c3"`. |
| `shifted(d_file: int, d_rank: int, board_size: int = 8) -> Position` | Returns a new position moved by the given offsets, wrapping with modulo `board_size`. |

### `Color` — `chess_game/pieces.py`

`Enum` with `WHITE` and `BLACK`.

### `Piece` (abstract) — `chess_game/pieces.py`

Base class for all pieces (`abc.ABC`).

| Member | Description |
|---|---|
| `_color` / `color` (read-only property) | Owning player. |
| `_position` / `position` (read-only property) | Current square. Only the piece's own move methods change it. |
| `can_capture(target: Position) -> bool` (abstract) | Whether this piece can capture a piece standing on `target`. |

### `Bishop(Piece)`

- `can_capture(target)`: `True` if `target` is on the same diagonal, i.e.
  `abs(Δfile) == abs(Δrank)` and the target is not its own square.

### `Rook(Piece)`

- `can_capture(target)`: `True` if `target` shares the same file or the same
  rank, and is not its own square.
- `move_up(steps: int, board_size: int = 8) -> None`: moves the rook `steps`
  squares up (rank + steps), wrapping from the top rank back to the bottom rank
  via `Position.shifted`.
- `move_right(steps: int, board_size: int = 8) -> None`: moves the rook `steps`
  squares right (file + steps), wrapping from the right-most file back to the
  left-most file via `Position.shifted`.

### `Board` — `chess_game/board.py`

Holds the board state.

| Member | Description |
|---|---|
| `Board(bishop: Bishop, rook: Rook, size: int = 8)` | Stores `_bishop`, `_rook`, and `_size` (all private). |
| `bishop_position -> Position` (read-only property) | The bishop's current square. |
| `rook_position -> Position` (read-only property) | The rook's current square. |
| `move_rook_up(steps: int) -> None` | Moves the rook up, wrapping around this board's size. |
| `move_rook_right(steps: int) -> None` | Moves the rook right, wrapping around this board's size. |
| `rook_can_capture_bishop() -> bool` | Set-up step 3. |
| `bishop_can_capture_rook() -> bool` | Set-up step 4. |
| `rook_on_bishop_square() -> bool` | `True` if the rook occupies the bishop's square. |
| `__str__()` | Optional ASCII rendering of the board for debugging/printing. |

### `CoinSide`, `Coin`, `Dice` — `chess_game/randomizer.py`

Randomness is isolated here and **injectable** so tests are deterministic.

| Member | Description |
|---|---|
| `CoinSide` | `Enum` with `HEADS` and `TAILS`. |
| `Coin(rng: random.Random \| None = None)` | Stores the given RNG, or a fresh `random.Random()`, as private `_rng`. |
| `Coin.toss() -> CoinSide` | Random heads/tails. |
| `Dice(count: int = 2, sides: int = 6, rng: random.Random \| None = None)` | Configurable dice set; stored as private `_count`, `_sides`, `_rng`. |
| `Dice.roll() -> int` | Returns the sum of the dice rolls. |

### Game types — `chess_game/game.py`

| Type | Description |
|---|---|
| `Direction` | `Enum` with `UP` and `RIGHT`. Records which way the rook moved in a round (used for output). |
| `Outcome` | `Enum`: `ROUND_SURVIVED`, `ROOK_CAPTURED_BY_BISHOP`, `ROOK_CAPTURED_BISHOP`. |
| `RoundResult` | Dataclass: `round_number`, `coin: CoinSide`, `direction`, `steps`, `start: Position`, `end: Position`, `outcome: Outcome`. |
| `GameResult` | Dataclass: `winner: Color`, `rounds: list[RoundResult]`, `reason: Outcome \| None` (`None` when the rook simply survived all rounds). |

### `Game` — `chess_game/game.py`

Orchestrates the simulation.

| Member | Description |
|---|---|
| `Game(board: Board, coin: Coin, dice: Dice, max_rounds: int = 15, output: Callable[[str], None] = print)` | Dependencies are injected for testability (stored as private `_board`, `_coin`, `_dice`, `_max_rounds`, `_output`); `output` lets tests capture printed lines. |
| `play_round(round_number: int) -> RoundResult` | Toss → roll → move (`board.move_rook_up` on heads, `board.move_rook_right` on tails) → evaluate → record and print. |
| `play() -> GameResult` | Runs rounds until a game-ending outcome or `max_rounds` is reached, then prints and returns the result. |

## Game Rules

Evaluated **only on the rook's landing square** after each move (squares passed
over do not count), in this order:

1. **Rook lands on c3** (the bishop's square) → the rook captures the bishop.
   **Instant win for Black (rook)**; a special message is printed announcing
   that the rook landed on the bishop's square and captured it. Game ends.
2. **Bishop can capture the rook** (rook lands on one of the bishop's
   diagonals) → **White (bishop) wins**. Game ends.
3. Otherwise the rook survives the round.

If the rook survives all 15 rounds → **Black (rook) wins**.

## Output Format

One line per round, followed by a final result, for example:

```
Round  1: Coin=TAILS -> RIGHT | Dice sum=7  | h1 -> g1 | survived
Round  2: Coin=HEADS -> UP    | Dice sum=8  | g1 -> g1 | survived
...
Round  9: Coin=HEADS -> UP    | Dice sum=2  | e3 -> e5 | captured by bishop
Result: White (bishop) wins in round 9.
```

Special message when the rook lands on the bishop:

```
*** The rook landed on c3 and captured the bishop! ***
Result: Black (rook) wins in round N.
```

## Testing

- Framework: `pytest` (dev dependency via `uv add --dev pytest`).
- One test module per source module, under `tests/`.
- Randomness is controlled by passing a seeded `random.Random`, or a stub
  object with the same `toss()` / `roll()` interface, into `Coin`, `Dice`, and `Game`.
- Integration testing is manual: `uv run main.py`.

## Tooling

- Python 3.13, managed with `uv`.
- Run the game: `uv run main.py`
- Run tests: `uv run pytest`
