"""Entry point: bishop on c3 vs. rook starting on h1, 15 rounds."""

from chess_game.board import Board
from chess_game.game import Game
from chess_game.pieces import Bishop, Color, Rook
from chess_game.position import Position
from chess_game.randomizer import Coin, Dice

SIMULATION_COUNT = 1000

def main() -> None:
    bishop_wins = 0
    rook_wins = 0
    for _ in range(SIMULATION_COUNT):
        bishop = Bishop(Color.WHITE, Position.from_notation("c3"))
        rook = Rook(Color.BLACK, Position.from_notation("h1"))
        board = Board(bishop, rook)
        game = Game(board, Coin(), Dice(), max_rounds=15, output=lambda _: None)
        result = game.play()
        if result.winner is Color.WHITE:
            bishop_wins += 1
        elif result.winner is Color.BLACK:
            rook_wins += 1

    print(f"Bishop wins: {bishop_wins} ({bishop_wins / SIMULATION_COUNT * 100:.2f}%)")
    print(f"Rook wins: {rook_wins} ({rook_wins / SIMULATION_COUNT * 100:.2f}%)")


if __name__ == "__main__":
    main()
