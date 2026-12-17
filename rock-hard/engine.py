r"""
======================================================
                    _      _                   _
     _ __ ___   ___| | __ | |__   __ _ _ __ __| |
    | '__/ _ \ / __| |/ / | '_ \ / _` | '__/ _` |
    | | | (_) | (__|   <  | | | | (_| | | | (_| |
    |_|  \___/ \___|_|\_\ |_| |_|\__,_|_|  \__,_|

======================================================
rock hard is a 6700 elo bot for the game "Intransitive" hosted
at meaf.us/rps2/

rock hard is licensed under the MIT license.
all rights reserved.
"""

from collections import namedtuple

from resources import State

"****************** core / constants / types ********************"

# we use custom state representation for fast performance

US, THEM = 0, 1


class Piece:
    NONE: int = 0
    OUR_R: int = 1
    OUR_P: int = 2
    OUR_S: int = 3
    THEIR_R: int = 4
    THEIR_P: int = 5
    THEIR_S: int = 6

    @staticmethod
    def from_state(state: State) -> int:
        match state:
            case State.myPaper:
                return Piece.OUR_P
            case State.myRock:
                return Piece.OUR_R
            case State.myScissors:
                return Piece.OUR_S
            case State.opPaper:
                return Piece.THEIR_P
            case State.opRock:
                return Piece.THEIR_R
            case State.opScissors:
                return Piece.THEIR_S
        return Piece.NONE

    @staticmethod
    def is_side(piece: int, side: int) -> bool:
        return piece <= Piece.OUR_S if side == US else piece >= Piece.THEIR_R


MOVE_VECTORS = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
PIECE_TO_WEAKNESS = {
    Piece.NONE: Piece.NONE,
    Piece.OUR_P: Piece.THEIR_R,
    Piece.OUR_S: Piece.THEIR_P,
    Piece.OUR_R: Piece.THEIR_S,
    Piece.THEIR_P: Piece.OUR_R,
    Piece.THEIR_S: Piece.OUR_P,
    Piece.THEIR_R: Piece.OUR_S,
}


def to_row(squ: int) -> int:
    return squ // 9


def to_col(squ: int) -> int:
    return squ // 9


"***************** board representation ********************"

# named tuple for performance
Move = namedtuple("Move", ["row", "col"])

movesets = [[] for _ in range(81)]


def init_movesets():
    for squ in range(81):
        row = squ // 9
        col = squ % 9

        for vec in MOVE_VECTORS:
            new_row = row + vec[0]
            new_col = col + vec[1]

            # out of bounds
            if new_col < 0 or new_row < 0 or new_col > 8 or new_row > 8:
                continue

            new_squ = new_row * 9 + new_col

            movesets[squ].append(new_squ)


class Board:
    # constructs a board from a 2d list
    def __init__(self, board_list: list[list[State]]):

        # 1d array faster
        self.board = []
        self.side_to_move = US

        for row in board_list:
            for state in row:
                self.board.append(Piece.from_state(state))

    # generates a list of legal moves, expects init_movesets to be called once beforehand
    def generate_moves(self) -> list[Move]:
        moves: list[Move] = []

        for src in range(81):
            if Piece.is_side(self.board[src], self.side_to_move):
                piece = self.board[src]
                for dst in movesets[src]:
                    if (
                        self.board[dst] == Piece.NONE
                        or self.board[dst] == PIECE_TO_WEAKNESS[piece]
                    ):
                        moves.append(Move(src, dst))

        return moves


"***************** engine implementation ********************"

"****************** entry point ********************"


def make_move(board: list[list[State]]) -> tuple[tuple[int, int], tuple[int, int]]:
    # TODO: make this work
    return ((0, 0), (0, 0))
