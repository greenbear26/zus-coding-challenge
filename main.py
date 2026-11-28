"""Entry point: bishop on c3 vs. rook starting on h1, 15 rounds."""

from chess_game.board import Board
from chess_game.game import Game
from chess_game.pieces import Bishop, Color, Rook
from chess_game.position import Position
from chess_game.randomizer import Coin, Dice


def main() -> None:
    bishop = Bishop(Color.WHITE, Position.from_notation("c3"))
    rook = Rook(Color.BLACK, Position.from_notation("h1"))
    board = Board(bishop, rook)
    Game(board, Coin(), Dice(), max_rounds=15).play()


if __name__ == "__main__":
    main()
