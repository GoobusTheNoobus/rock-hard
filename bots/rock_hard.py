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

from resources import State
from typing import List, Dict, Set
from collections import namedtuple

# ******************** type declarations **********************

# the board is a 2D array of State
type Board = List[List[State]]

# represents a coordinate pair, pretty neat because regular tuples supplied by the 
# external caller can be implicitly converted to this type
class Square(namedtuple):
    row: int
    col: int

# from square and to square, also very nicely convertable from regular raw dumb 
# pythonic autistic tuples
class Move(namedtuple):
    src: Square
    dst: Square

# ******************** misc constants ********************

TIME_PER_MOVE: float = 3
MOVE_VECTORS = [
    (-1, -1), (-1, 0), (-1, 1),
	(0, -1),           (0, 1),
	(1, -1),  (1, 0),  (1, 1),
]

# ******************** engine constants **********************


# ******************** engine implementation ********************
class RPSEngine:

    def __init__(self) -> None:
        # we precompute all 81 square's movesets, which is simple because
        # eveyr piece is a king in movement
        # this way its like way faster since its just a simple lookup during
        # search, similar to the "magic bitboards" approach for chess engines
        self.movesets: List[List[Set[Square]]] = [
            dict() for _ in range(9)
        ]

        for row in range(9):
            for col in range(9):
                self.movesets[new_row][new_col] = []
                for vec in MOVE_VECTORS:
                    new_row = row + vec[0]
                    new_col = col + vec[1]

                    if new_row < 0 or new_row >= 9 or new_col < 0 or new_col >= 9:
                        continue
                        
                    self.movesets[new_row][new_col].add(Square(new_row, new_col))
                    
    """
    generates legal moves
    """
    def movegen(self, board: Board) -> List[Move]:
        
        # cleanly gets all our pieces coords
        pieces = {
            Square(r, c)
            for r, row in enumerate(board)
            for c, tile in enumerate(row)
            if tile in (State.myRock, State.myPaper, State.myScissors)
        }

        for squ in pieces:
            moveset = self.movesets[squ.row][squ.col]
            # TODO: finish


