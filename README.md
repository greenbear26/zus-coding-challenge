# Bishop vs. Rook

A simulation of a "special" chess game in which White has only a **bishop** and
Black has only a **rook**. The black rook makes random moves for 15 rounds while
the white bishop stays fixed on c3. The rook's player wins if the rook survives
all 15 rounds.

### AI Conversation
The conversation for the development of this project resides in `claude-conversation.txt`. 

### Architecture
The full architecture for this project resides in `ARCHITECTURE.md`.

### Github
To see the full git logs for this project, go to this [link](https://github.com/greenbear26/zus-coding-challenge).

## Solution

### Set Up

| Requirement | Where it is solved |
|---|---|
| 1. Classes for the two pieces | `Piece` (abstract base), `Bishop`, and `Rook` in [`chess_game/pieces.py`](chess_game/pieces.py) |
| 2. Board state representation | `Position` in [`chess_game/position.py`](chess_game/position.py) and `Board` in [`chess_game/board.py`](chess_game/board.py) |
| 3. Can the rook capture the bishop? | `Board.rook_can_capture_bishop()`, which uses `Rook.can_capture()` |
| 4. Can the bishop capture the rook? | `Board.bishop_can_capture_rook()`, which uses `Bishop.can_capture()` |

- **Board:** 8×8. Each square is a `Position(file, rank)` with zero-based
  indices (`a1` = `(0, 0)`, `h8` = `(7, 7)`). Squares are converted to and from
  algebraic notation such as `"c3"` only for input and output.
- **Bishop:** can capture a piece on a square that is the same number of files
  away as ranks away, i.e. on one of its diagonals.
- **Rook:** can capture a piece on the same file or the same rank.
- **No blocking:** each side has only one piece, so nothing can stand in a path
  and every capture check is a simple geometry check.

### Problem: The Rook's Survival

[`Game`](chess_game/game.py) runs the simulation. The rook starts on **h1**
and the bishop stays on **c3**. Each round:

1. **Toss a coin** (`Coin`): heads moves the rook up, tails moves it right.
2. **Roll two six-sided dice** (`Dice`): the rook moves by the sum of the two dice (2–12 squares).
3. **Move the rook with wraparound:** moving past the right-most file brings it
   back on the left-most file, and moving past the top rank brings it back on the
   bottom rank. A move of 8 is a full lap, so the rook ends on the square it started from.
4. **Check the square the rook lands on:**
   - If it is **c3**, the rook captures the bishop. **Black (rook) wins
     immediately** and a special message is printed.
   - If it is on one of the bishop's diagonals, the bishop captures the rook.
     **White (bishop) wins.**
   - Otherwise the rook survives the round.

If the rook survives all 15 rounds, **Black (rook) wins**. The coin result, dice
sum, and rook position are printed for every round.

### Assumptions

- **Only the landing square counts.** Squares the rook passes over while moving
  are not checked, because the bishop does not move during the rook's turn.
- **Landing on the bishop's square is a rook win.** The rook captures the
  bishop and the game ends immediately.

### Design

- **One responsibility per class:** `Position`, the pieces, `Board`, `Coin`/`Dice`
  and `Game` each handle one part of the problem.
- **Encapsulation:** internal attributes are private (prefixed with `_`) and
  exposed only through read-only properties or methods.
- **Testable randomness:** the random number generator, the coin, the dice and
  the output function can all be passed in, so tests can control every toss and roll.

The full design is in [ARCHITECTURE.md](ARCHITECTURE.md).

### Language
Python was used as the language of choice for this project, as it has the object oriented design principles we need as well as being easy to use and deploy. This project doesn't require tight runtimes, so using a language like python was okay. Using python allowed for easier running of the program, but it also has no native private attributes, making true information hiding impossible. This doesn't matter as long as convention is followed, but a language with native private attributes like Java or Go would allow for true information hiding.

### Key Strengths

- **Injectable randomness** allows for consistent testing of the game
- **Notation conversion** only at the edges allows for easier operations internally while keeping views understandable
- **Results as data**, separate from printing. RoundResult and GameResult are values, and printing happens on top of them.

### Key Weaknesses

- **Board class is specific** to this problem, would require modifications to complete a different problem

### Tradeoffs

- The Rook class has 2 move methods for moving up and right, which could've been reduced to 1 with an additional direction parameter
    - I chose this method because I thought the 2 methods would be easier to read and not change the code too much, but we could equivalently use the other method
- The Board class having methods to expose the bishop and rook's ability to capture each other requires 2 additional method wrappers
    - This does allow for better encapsulation, as the alternative is to expose the Bishop and Rook objects from the Board class
- The Position class being immutable requires additional object construction everytime a piece changes position
    - However, this does help with preventing mistakes in changing internal properties of these Piece classes

## How to Run

### Prerequisites

- [uv](https://docs.astral.sh/uv/), the Python package and project manager.
  uv installs Python 3.13 automatically if it is missing.

### Run the game

```bash
uv run main.py
```

Each run is random. Example output:

```
Start: bishop on c3, rook on h1
Round  1: Coin=HEADS -> UP    | Dice sum=4  | h1 -> h5 | survived
Round  2: Coin=TAILS -> RIGHT | Dice sum=11 | h5 -> c5 | survived
Round  3: Coin=HEADS -> UP    | Dice sum=4  | c5 -> c1 | survived
Round  4: Coin=TAILS -> RIGHT | Dice sum=11 | c1 -> f1 | survived
Round  5: Coin=TAILS -> RIGHT | Dice sum=6  | f1 -> d1 | survived
Round  6: Coin=HEADS -> UP    | Dice sum=10 | d1 -> d3 | survived
Round  7: Coin=HEADS -> UP    | Dice sum=6  | d3 -> d1 | survived
Round  8: Coin=HEADS -> UP    | Dice sum=6  | d1 -> d7 | survived
Round  9: Coin=HEADS -> UP    | Dice sum=12 | d7 -> d3 | survived
Round 10: Coin=TAILS -> RIGHT | Dice sum=7  | d3 -> c3 | captured the bishop
*** The rook landed on c3 and captured the bishop! ***
Result: Black (rook) wins in round 10.
```

Other possible endings:

```
Result: White (bishop) wins in round N.
Result: Black (rook) wins - survived all 15 rounds.
```

### Run the tests

```bash
uv run pytest
```

There is one unit-test module per source module in [`tests/`](tests/). The
`Game` tests use a scripted coin and dice to check each game path exactly,
plus seeded random games to check that results are consistent.

## Project Structure

```
├── main.py              # Entry point: bishop on c3, rook on h1, 15 rounds
├── chess_game/
│   ├── position.py      # Position: a square, notation parsing, wraparound
│   ├── pieces.py        # Color, Piece, Bishop, Rook
│   ├── board.py         # Board: board state and capture checks
│   ├── randomizer.py    # CoinSide, Coin, Dice
│   └── game.py          # Game loop, round and game results
├── tests/               # Unit tests (pytest)
└── ARCHITECTURE.md      # Design document
```
