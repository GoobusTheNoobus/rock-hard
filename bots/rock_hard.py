"""
===========================================================================
                                                               
                          █             █                        █ 
      ▄ ▄▄   ▄▄▄    ▄▄▄   █   ▄         █ ▄▄    ▄▄▄    ▄ ▄▄   ▄▄▄█ 
      █▀  ▀ █▀ ▀█  █▀  ▀  █ ▄▀          █▀  █  ▀   █   █▀  ▀ █▀ ▀█ 
      █     █   █  █      █▀█     ▀▀▀   █   █  ▄▀▀▀█   █     █   █ 
      █     ▀█▄█▀  ▀█▄▄▀  █  ▀▄         █   █  ▀▄▄▀█   █     ▀█▄██ 

                                                               
===========================================================================
2000iq, 3600 elo bot for the game "Intransitive."

Rock Hard is licensed under the MIT license.
Copyright (C) 2026 David Huang, Ryan Xie
"""
VERSION: str = "v0.1.0"

from resources import *
from typing import List, Dict, Set, NamedTuple
from enum import Enum
import math

# ******************** type declarations **********************

# the board is a 2D array of State
type Board = List[List[State]]

# represents a coordinate pair, pretty neat because regular tuples supplied by the 
# external caller can be easily converted to this type
class Square(NamedTuple):
    row: int
    col: int

# from square and to square, also very nicely convertable from regular raw dumb 
# pythonic autistic tuples
class Move(NamedTuple):
    src: Square
    dst: Square

class Side(Enum):
    US = 0
    OP = 1

# ******************** misc constants ********************

TIME_PER_MOVE: float = 3
MOVE_VECTORS = [
    (-1, -1), (-1, 0), (-1, 1),
	(0, -1),           (0, 1),
	(1, -1),  (1, 0),  (1, 1),
]
MY_STATES = {State.myPaper, State.myRock, State.myScissors}
OPP_STATES = {State.opPaper, State.opRock, State.opScissors}
CAPTURES = {
    State.myPaper: State.opRock, 
    State.myRock: State.opScissors, 
    State.myScissors: State.opPaper,
    State.opPaper: State.myRock,
    State.opRock: State.myScissors,
    State.opScissors: State.myPaper    
}

# ******************** engine constants **********************

# put constants related to search or eval here
INFINITY = float("inf")
CHECKMATE_SCORE: float = 100

# ******************** engine implementation ********************
class RPSEngine:

    def __init__(self) -> None:
        # none initially. we keep a state so we can avoid passing arguments 
        # through every single call
        self.board = None

        # used for our Negamax Algorithm (RIP, Mateo O. Algo)
        self.side_to_move = Side.US

        # we precompute all 81 square's movesets, which is simple because
        # every piece is a king in movement
        # this way its like way faster since it's just a simple lookup during
        # search, similar to the "magic bitboards" approach for chess engines
        self.movesets: List[List[Set[Square]]] = [
            [set() for _ in range(9)] for _ in range(9)
        ]

        for row in range(9):
            for col in range(9):
                for vec in MOVE_VECTORS:
                    new_row = row + vec[0]
                    new_col = col + vec[1]

                    if new_row < 0 or new_row >= 9 or new_col < 0 or new_col >= 9:
                        continue
                        
                    self.movesets[row][col].add(Square(new_row, new_col))
                    
    """
    generates legal moves, supports both sides
    """
    def movegen(self) -> List[Move]:
        
        # cleanly gets all our pieces coords
        pieces = {
            Square(r, c)
            for r, row in enumerate(self.board)
            for c, tile in enumerate(row)
            if tile in (
                MY_STATES if self.side == Side.US 
                else OPP_STATES
            )
        }

        moves: List[Move] = []

        for squ in pieces:
            moveset = self.movesets[squ.row][squ.col]
            piece = self.board[squ.row][squ.col]
            for dst in moveset:
                corner = 0 if self.side_to_move == Side.US else 9

                # disallow our own pieces from moving into the corner
                if dst.row == corner and dst.col == corner:
                    continue

                piece_there = self.board[dst.row][dst.col]
                if piece_there == State.empty or piece_there == CAPTURES[piece]:
                    moves.append(Move(squ, dst))

        return moves

    """returns the captured state"""
    def do_move(self, move: Move) -> State:
        captured = self.board[move.src.row][move.src.col]
        self.board[move.dst.row][move.dst.col] = self.board[move.src.row][move.src.col]
        self.board[move.src.row][move.src.col] = State.empty

        return captured

    """undos a move"""
    def undo_move(self, move: Move, captured: State) -> State:
        self.board[move.src.row][move.src.col] = self.board[move.dst.row][move.dst.col]
        self.board[move.dst.row][move.dst.col] = captured
        

    def evaluate(self) -> float:
        my_total_piece_weight = 0
        opp_total_piece_weight = 0
        matrix_of_values = [
            [8, 8, 8, 8, 8, 8, 8, 8, 8],
            [7, 7, 7, 7, 7, 7, 7, 7, 8],
            [6, 6, 6, 6, 6, 6, 6, 7, 8],
            [5, 5, 5, 5, 5, 5, 6, 7, 8],
            [4, 4, 4, 4, 4, 5, 6, 7, 8],
            [3, 3, 3, 3, 4, 5, 6, 7, 8],
            [2, 2, 2, 3, 4, 5, 6, 7, 8],
            [1, 1, 2, 3, 4, 5, 6, 7, 8],
            [0, 1, 2, 3, 4, 5, 6, 7, 8]
        ]
        for i in range(9):
            for j in range(9):
                piece = self.board[i][j]
                if piece == State.myPaper or piece == State.myRock or piece == State.myScissors:
                    my_total_piece_weight += matrix_of_values[i][j]
                elif piece == State.opRock or piece == State.opScissors or piece == State.opPaper:
                    opp_total_piece_weight += 8 - matrix_of_values[i][j]

        return my_total_piece_weight - opp_total_piece_weight

    """recursive alpha-beta negamax dfs algorithm, returns search score"""
    def negamax(self, is_root: bool, depth: int, alpha: float, beta: float) -> float:

        # leaf node
        if depth == 0:
            return self.evaluate()

        moves = self.movegen()
        if len(moves) == 0:
            return -CHECKMATE_SCORE

        best_score = -INFINITY
        
        # iterate moves
        for move in moves:
            captured = self.do_move(move)

            score = -self.negamax(depth - 1, -beta, -alpha)

            self.undo_move(move, captured)

            if score >best_score:
                best_score = score

            alpha = max(score, alpha)

            if alpha >= beta:
                break

        return best_score 

        


