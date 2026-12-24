import numpy as np
from copy import deepcopy
import pygame

import pieces as P

class Chess:
    def __init__(self, auto_claim_draws=True, visualize=False):
        self.board0 = [0] * 64
        self.board1 = [0] * 64
        self.player = 1
        self.pieces = []
        self.check = []
        self.check_tmp = []
        self.auto_claim_draws = auto_claim_draws
        self.castling_rights = {1: [True, True], -1: [True, True]}  # kingside, queenside
        self.en_passant = None  # target square index
        self.halfmove_clock = 0
        self.position_history = {}
        self.result = 2
        self.draw_reason = None
        # Pawn rows map board rows 1..6; other pieces map rows 0..7.
        self.moves = [
            [[[0] * width for _ in range(8)] for _ in range(rows)]
            for rows, width in [(6,16),(8,14),(8,8),(8,13),(8,27),(8,10)]
        ]
        self.row_count = 8
        self.column_count = 8
        self.action_size = sum ((8 * width * rows) for rows, width in [(6,16),(8,14),(8,8),(8,13),(8,27),(8,10)])
        self.valid_moves = {}

        self.visualize = visualize
        if visualize:
            self.board = pygame.image.load('icons/board.svg').convert()

    PROMOTIONS = (5, 2, 4, 3)  # queen, rook, bishop, knight
    PROMOTION_NAMES = "QRBH"

    def initialization(self):
        self.__init__(self.auto_claim_draws)

        # pjesaci
        for i in range(8):
            pawn = P.Pawn(1, i, -1, self.visualize)
            self.pieces.append(pawn)
            self.board0[8 + i] = pawn.side * pawn.abs
            self.board1[55 - i] = -1 * pawn.side * pawn.abs

            pawn = P.Pawn(6, i, 1, self.visualize)
            self.pieces.append(pawn)
            self.board0[48 + i] = pawn.side * pawn.abs
            self.board1[15 - i] = -1 * pawn.side * pawn.abs

        # kule
        for i in [0, 7]:
            rook = P.Rook(0, i, -1, self.visualize)
            self.pieces.append(rook)
            self.board0[i] = rook.side * rook.abs
            self.board1[63 - i] = -1 * rook.side * rook.abs

            rook = P.Rook(7, i, 1, self.visualize)
            self.pieces.append(rook)
            self.board0[56 + i] = rook.side * rook.abs
            self.board1[7 - i] = -1 * rook.side * rook.abs

        # konji
        for i in [1, 6]:
            knight = P.Knight(0, i, -1, self.visualize)
            self.pieces.append(knight)
            self.board0[i] = knight.side * knight.abs
            self.board1[63 - i] = -1 * knight.side * knight.abs

            knight = P.Knight(7, i, 1, self.visualize)
            self.pieces.append(knight)
            self.board0[56 + i] = knight.side * knight.abs
            self.board1[7 - i] = -1 * knight.side * knight.abs      

        # lovci
        for i in [2, 5]:
            bishop = P.Bishop(0, i, -1, self.visualize)
            self.pieces.append(bishop)
            self.board0[i] = bishop.side * bishop.abs
            self.board1[63 - i] = -1 * bishop.side * bishop.abs

            bishop = P.Bishop(7, i, 1, self.visualize)
            self.pieces.append(bishop)
            self.board0[56 + i] = bishop.side * bishop.abs
            self.board1[7 - i] = -1 * bishop.side * bishop.abs

        # kraljice
        queen = P.Queen(0, 3, -1, self.visualize)
        self.pieces.append(queen)
        self.board0[3] = queen.side * queen.abs
        self.board1[60] = -1 * queen.side * queen.abs

        queen = P.Queen(7, 3, 1, self.visualize)
        self.pieces.append(queen)
        self.board0[59] = queen.side * queen.abs
        self.board1[4] = -1 * queen.side * queen.abs

        # kralj
        king = P.King(0, 4, -1, self.visualize)
        self.pieces.append(king)
        self.board0[4] = king.side * king.abs
        self.board1[59] = -1 * king.side * king.abs

        king = P.King(7, 4, 1, self.visualize)
        self.pieces.append(king)
        self.board0[60] = king.side * king.abs
        self.board1[3] = -1 * king.side * king.abs

        self.refresh_moves()
        self.record_position()

    def position_print0(self):
        print('    ', end='')
        for i in range(ord('a'), ord('i')):
            print(chr(i), end='  ')
        print('')
        for i in range(8):
            print(8-i, end=' ')
            for j in range(8):
                if self.board0[8 * i + j] < 0:
                    print(' ' + str(self.board0[8 * i + j]), end='')
                else:
                    print('  ' + str(self.board0[8 * i + j]), end='')
            print('')

    def position_print1(self):
        print('    ', end='')
        for i in range(ord('a'), ord('i')):
            print(chr(i), end='  ')
        print('')
        for i in range(8):
            print(8-i, end=' ')
            for j in range(8):
                if self.board1[8 * i + j] < 0:
                    print(' ' + str(self.board1[8 * i + j]), end='')
                else:
                    print('  ' + str(self.board1[8 * i + j]), end='')
            print('')

    def at(self, i, j, board, by_side):
        if 0 <= i < 8 and 0 <= j < 8:
            return board[8 * i + j] * by_side
        return 0
    
    def is_attacked(self, board, square, by_side):
        r, c = divmod(square, 8)

        # Work backwards from the target square.
        if any(self.at(r+by_side, c+d, board, by_side) == 1 for d in (-1, 1)):
            return True
        if any(self.at(r+a,c+b, board, by_side) == 3 for a in (-2,-1,1,2)
               for b in (-2,-1,1,2) if abs(a)+abs(b)==3):
            return True
        for a in (-1,0,1):
            for b in (-1,0,1):
                if not (a or b):
                    continue
                i,j=r+a,c+b
                distance=1
                while 0 <= i < 8 and 0 <= j < 8:
                    p=self.at(i,j, board, by_side)
                    if p:
                        if p == 5 or p == (4 if a and b else 2) or (p == 6 and distance == 1):
                            return True
                        break
                    i+=a; j+=b; distance+=1
        return False

    def check_checked(self, side):
        # Boolean result; independent of cached piece moves.
        return self.is_attacked(self.board0, self.board0.index(6*side), -side)

    def refresh_moves(self):
        self.valid_moves.clear()

        kings = {p.side:p for p in self.pieces if isinstance(p, P.King)}
        for p in self.pieces:
            if isinstance(p, P.King):
                p.attacking = [] 
                p.valid_moves = []
                for a in (-1,0,1):
                    for b in (-1,0,1):
                        if a == 0 and b == 0:
                            continue
                        i1 = p.i + p.side * a
                        j1 = p.j + p.side * b
                        if 0 <= i1 < 8 and 0 <= j1 < 8:
                            att = 8 * i1 + j1
                            p.attacking.append(att)
                            if self.board0[att] * p.side <= 0:
                                p.valid_moves.append(1)
                            else:
                                p.valid_moves.append(-1)
                        else:
                            p.attacking.append('x') 
                            p.valid_moves.append(0)

                if p.side == 1:
                    home = 7
                else:
                    home = 0

                for idx, dest in enumerate((6, 2)):
                    if idx == 0:
                        rook_col = 7
                        between = (5, 6)
                    else:
                        rook_col = 0
                        between = (1, 2, 3)
                    at_home = (p.i,p.j)==(home,4)

                    if at_home:
                        p.attacking.append(home * 8 + dest)
                    else:
                        p.attacking.append('x')

                    possible = (at_home and self.castling_rights[p.side][idx]
                                and self.board0[home * 8 + rook_col] == 2 * p.side
                                and all(self.board0[home * 8 + c] == 0 for c in between))
                    
                    if possible:
                        p.valid_moves.append(1)
                    elif at_home:
                        p.valid_moves.append(-1)
                    else:
                        p.valid_moves.append(0)

            else:
                p.valid_positions(self.board0, [], kings[-p.side])
                if isinstance(p, P.Pawn):
                    if p.side == self.player and self.en_passant is not None:
                        for idx in (0, 2):
                            t = p.attacking[idx]
                            if (t == self.en_passant and self.board0[t] == 0
                                and p.i == (3 if p.side == 1 else 4)
                                and self.board0[t + 8 * p.side] == -p.side):
                                p.valid_moves[idx] = 1

                    old_moves=p.valid_moves[:3]
                    old_targets=p.attacking[:3]
                    p.valid_moves.extend([0]*12)
                    p.attacking.extend(['x']*12)
                    if (p.i == 1 and p.side == 1) or (p.i == 6 and p.side == -1):
                        for direction, (value, t) in enumerate(zip(old_moves, old_targets)):
                            if t == 'x':
                                p.valid_moves[direction] = 0
                            else:
                                p.valid_moves[direction] = -1
                            for choice in range(4):
                                idx = 4 + 4 * direction + choice
                                p.valid_moves[idx] = value
                                p.attacking[idx] = t

    def _candidate(self, piece, i, j, move_index, side):
        p = None
        for pi in self.pieces:
            if (pi.abs - 1 == piece and pi.i == i and pi.j == j and pi.side == side):
                p = pi
                break

        if p is None or not 0 <= move_index < len(p.valid_moves) or p.valid_moves[move_index] != 1:
            return None
        
        t = p.attacking[move_index]
        if t == 'x' or abs(self.board0[t]) == 6:
            return None
        
        source = i * 8 + j
        capture = t
        rook_move = None
        promotion = None
        if p.abs == 1:
            if move_index >= 4:
                promotion = self.PROMOTIONS[(move_index - 4) % 4]

            elif t % 8 != j and self.board0[t] == 0:
                if t != self.en_passant or side != self.player:
                    return None
                
                capture = t + 8 * side
                if self.board0[capture] != -side:
                    return None
                
        if p.abs == 6 and move_index in (8, 9):
            if move_index == 8:
                step = 1
            else:
                step = -1

            if self.is_attacked(self.board0, source, -side):
                return None
            
            transit = self.board0.copy()
            transit[source] = 0
            transit[source + step] = 6 * side
            if self.is_attacked(transit, source + step, -side):
                return None

            if step == 1:
                rook_move = (i * 8 + 7, source + step)
            else:
                rook_move = (i * 8, source + step)
            
        transit = self.board0.copy()
        transit[source] = 0
        transit[capture] = 0
        transit[t] = side * (promotion or p.abs)
        if rook_move:
            a, b=rook_move
            transit[b] = transit[a] 
            transit[a] = 0

        if self.is_attacked(transit, transit.index(6 * side), -side):
            return None
        
        return p, t, capture, rook_move, promotion, transit

    def pseudo_valid_moves(self, player_side=None):
        if player_side:
            side = player_side
        else:
            side = self.player
        valid=deepcopy(self.moves)

        for p in self.pieces:
            if p.side == side:
                if p.abs == 1:
                    r = p.i - 1
                else:
                    r = p.i
                valid[p.abs - 1][r][p.j][:] = p.valid_moves
        return valid

    def simulate_move(self, piece, i, j, move_index, player_side):
        if piece == 0:
            r = i + 1
        else:
            r = i

        return self._candidate(piece, r, j, move_index, player_side) is not None

    def simulate_valid_moves(self, pseudo_valid, player_side):
        valid = deepcopy(pseudo_valid)

        for p in self.pieces:
            if p.side != player_side:
                continue

            piece = p.abs - 1
            row = p.i - 1 if piece == 0 else p.i

            for move_index, value in enumerate(p.valid_moves):

                if value != 1:
                    continue

                candidate = self._candidate(
                    piece,
                    p.i,
                    p.j,
                    move_index,
                    player_side
                )

                if candidate is None:
                    valid[piece][row][p.j][move_index] = -1

        return valid

    def legal_mask(self, side=None):
        if side is None:
            side = self.player

        if side not in self.valid_moves:
            self.valid_moves[side] = self.simulate_valid_moves(
                self.pseudo_valid_moves(side),
                side
            )

        return self.valid_moves[side]

    def move_to_code(self, move):
        move = move.upper().strip().replace("N", "H")

        if move in ("O-O", "0-0", "O-O-O", "0-0-0"):
            if self.player == 1:
                rank = '1'
            else:
                rank = '8'
            move = "E" + rank + "K" + ("G" if len(move) == 3 else "C") + rank

        if len(move) not in (5,6) or move[0] not in 'ABCDEFGH' or move[3] not in 'ABCDEFGH' or move[1] not in '12345678' or move[4] not in '12345678':
            return False
        
        i = 8 - int(move[1])
        j = ord(move[0]) - 65
        t = (8 - int(move[4])) * 8 + ord(move[3]) - 65

        for p in self.pieces:
            if (p.i, p.j, p.show) != (i, j, move[2]):
                continue

            if p.abs==1 and t//8 in (0, 7):
                if len(move) == 6:
                    choice = move[5]
                else:
                    choice = 'Q'
                if choice not in self.PROMOTION_NAMES:
                    return False
                
                for idx in range(4, len(p.attacking)):
                    if p.attacking[idx] == t and (idx - 4) % 4 == self.PROMOTION_NAMES.index(choice):
                        return p.abs - 1, i, j, idx
                    
            elif len(move) == 5 and t in p.attacking:
                return p.abs-1, i, j, p.attacking.index(t)
        return False

    def code_to_move(self, piece, i, j, move_index):
        for p in self.pieces:
            if (p.abs-1 ,p.i, p.j) == (piece, i, j) and 0 <= move_index < len(p.attacking):
                t = p.attacking[move_index]
                if t != 'x':
                    move = chr(65 + j) + str(8 - i) + p.show + chr(65 + t % 8) + str(8 - t // 8)
                    if piece == 0 and move_index >= 4:
                        move += self.PROMOTION_NAMES[(move_index - 4) % 4]
                    return move
        return False

    def position_key(self):
        # An EP target matters only when a legal EP capture exists.
        ep=None
        if self.en_passant is not None:
            for p in self.pieces:
                if p.side == self.player and p.abs == 1:
                    if any(p.attacking[idx] == self.en_passant and self._candidate(0, p.i, p.j, idx, p.side) is not None for idx in (0, 2)):
                        ep = self.en_passant
                        break
        return (tuple(self.board0), self.player, tuple(self.castling_rights[1]), tuple(self.castling_rights[-1]), ep)

    def record_position(self):
        key = self.position_key()
        self.position_history[key] = self.position_history.get(key, 0) + 1
        return self.position_history[key]

    def insufficient_material(self):
        remaining = [p for p in self.pieces if p.abs!=6]
        if not remaining:
            return True
        if len(remaining) == 1 and remaining[0].abs in (3,4):
            return True
        return all(p.abs == 4 for p in remaining) and len({(p.i + p.j) % 2 for p in remaining}) == 1

    def dead_position(self):
        # Common material cases, plus a proof for permanently frozen pawn walls.
        if self.insufficient_material():
            return True
        if any(p.abs not in (1,6) for p in self.pieces) or self.en_passant is not None:
            return False
        
        # A pawn with an open forward square rules out our frozen-wall proof.
        if any(self.board0[(p.i-p.side)*8+p.j]==0 for p in self.pieces if p.abs==1):
            return False
        
        # Explore king-only positions. If any pawn move, capture, or mate is
        # reachable, this conservative proof cannot declare a dead position.
        start=(self.board0.index(6),self.board0.index(-6),self.player)
        walls=[v if abs(v)==1 else 0 for v in self.board0]
        pawns=[(i,v) for i,v in enumerate(walls) if v]
        stack=[start]; seen={start}
        while stack:
            w,b,side=stack.pop()
            board=walls.copy(); board[w]=6; board[b]=-6
            king=w if side==1 else b
            for source,owner in pawns:
                if owner!=side:
                    continue
                r,c=divmod(source,8)
                for dc in (-1,0,1):
                    rr,cc=r-side,c+dc
                    if not (0<=rr<8 and 0<=cc<8):
                        continue
                    target=rr*8+cc
                    if (dc and board[target]!=-side) or (not dc and board[target]!=0):
                        continue
                    # Even a pseudo-legal pawn move invalidates this proof.
                    # This also conservatively covers initial double advances.
                    return False
            has_move=False
            r,c=divmod(king,8)
            for dr in (-1,0,1):
                for dc in (-1,0,1):
                    if not (dr or dc) or not (0<=r+dr<8 and 0<=c+dc<8):
                        continue
                    t=(r+dr)*8+c+dc
                    if board[t]*side>0 or abs(board[t])==6:
                        continue
                    trial=board.copy();trial[king]=0;trial[t]=6*side
                    if self.is_attacked(trial,t,-side):
                        continue
                    if board[t]:
                        return False
                    has_move=True
                    state=(t,b,-side) if side==1 else (w,t,-side)
                    if state not in seen:
                        seen.add(state);stack.append(state)
            if not has_move and self.is_attacked(board,king,-side):
                return False
        return True

    def can_claim_draw(self, move=None):
        """For strict mode, test the current position or a proposed legal move."""
        if self.result!=2:
            return False
        if self.halfmove_clock>=100 or self.position_history.get(self.position_key(),0)>=3:
            return True
        if move is None:
            return False
        code=self.move_to_code(move) if isinstance(move,str) else move
        if not code:
            return False
        clone=deepcopy(self)
        clone.auto_claim_draws=False
        result=clone.turn(*code,clone.legal_mask(),clone.player)
        return result!=-2 and (clone.halfmove_clock>=100 or clone.position_history.get(clone.position_key(),0)>=3)

    def claim_draw(self, move=None):
        if not self.can_claim_draw(move):
            return False
        self.result=0
        self.draw_reason="claimed draw"
        return True

    def turn(self, piece, i, j, move_index, valid_moves, player_side):
        if self.result != 2 or player_side != self.player:
            return -2

        if piece == 0:
            row = i - 1
        else:
            row = i

        candidate=self._candidate(piece, i, j, move_index, player_side)
        if candidate is None:
            return -2

        if valid_moves is not None:
            if valid_moves[piece][row][j][move_index] != 1:
                return -2
        
        p, t, capture, rook_move, promotion, board = candidate
        source = i * 8 + j
        captured = self.board0[capture]

        if p.abs == 6:
            self.castling_rights[player_side] = [False, False]

        for side in (1, -1):
            if side == 1:
                home = 56
            else:
                home = 0

            for idx, corner in enumerate((home + 7, home)):
                if (p.abs == 2 and player_side == side and source == corner) or (captured == 2 * side and capture == corner):
                    self.castling_rights[side][idx] = False

        if p.abs == 1 or captured:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        if p.abs == 1 and abs(t - source) == 16:
            self.en_passant = (source + t) // 2
        else:
            self.en_passant = None

        self.pieces[:] = [q for q in self.pieces if q.i * 8 + q.j != capture]

        if rook_move:
            a, b = rook_move
            rook = next(q for q in self.pieces if q.i * 8 + q.j == a)
            rook.i, rook.j = divmod(b, 8)
        if promotion:
            cls = {5:P.Queen, 2:P.Rook, 4:P.Bishop, 3:P.Knight}[promotion]
            self.pieces[self.pieces.index(p)] = cls(*divmod(t, 8), player_side, self.visualize)
        else:
            p.i, p.j = divmod(t, 8)
        self.board0[:] = board
        self.board1[:] = [-x for x in board[::-1]]
        self.player = -player_side
        self.refresh_moves()
        self.check = self.check_checked(self.player)
        repeats = self.record_position()
        mask = self.legal_mask()
        if not any(1 in cell for layer in mask for row in layer for cell in row):
            self.result = player_side if self.check else 0
            if not self.check:self.draw_reason = "stalemate"
        elif self.dead_position():
            self.result = 0 
            self.draw_reason = "dead position"
        elif repeats >= 5 or (self.auto_claim_draws and repeats >= 3):
            self.result = 0 
            self.draw_reason = "fivefold repetition" if repeats >= 5 else "threefold repetition"
        elif self.halfmove_clock >= 150 or (self.auto_claim_draws and self.halfmove_clock>=100):
            self.result=0 
            self.draw_reason="75-move rule" if self.halfmove_clock>=150 else "50-move rule"
        return self.result

    def player_move(self, player_side):
        move = input('Enter valid move: ')
        if move.strip().lower() == 'claim':
            return 0 if self.claim_draw() else -2
        code = self.move_to_code(move)
        if not code:
            return -2
        return self.turn(*code,self.legal_mask(player_side), player_side)

    def get_initial_state(self):
        state = Chess(self.auto_claim_draws)
        state.initialization()
        return state

    def get_next_state(self, state, action, player_side):
        new_state = deepcopy(state)

        piece, i, j, move_index = self.index_to_move(action)

        if piece == 0:
            i += 1

        result = new_state.turn(
            piece, i, j, move_index,
            None, player_side
        )

        if result == -2:
            raise ValueError("Illegal action")

        return new_state

    def get_value_and_terminated(self, state, action):
        if state.result == 2:
            return 0, False

        if state.result == 0:
            return 0, True

        return state.result * -state.player, True

    def index_to_move(self, index):
        if index < 0:
            return False

        shapes = [
            (6, 8, 16),
            (8, 8, 14),
            (8, 8, 8),
            (8, 8, 13),
            (8, 8, 27),
            (8, 8, 10)
        ]
        offset = 0

        for p, piece in enumerate(shapes):
            check = piece[0] * piece[1] * piece[2]
            if index < (offset + check):
                i, j, move_index = np.unravel_index(index - offset, piece)
                return p, i, j, move_index
            else:
                offset += check

        return False

    def get_valid_moves(self, state):
        if state.result != 2:
            return np.zeros(self.action_size, dtype=np.uint8)

        return np.concatenate([
            (np.array(layer) == 1).reshape(-1)
            for layer in state.legal_mask()
        ]).astype(np.uint8)

    def get_opponent(self, player):
        return -player

    def get_opponent_value(self, value):
        return -value

    def get_encoded_state(self, state):
        board = np.array(state.board0).reshape(8, 8)

        # Channels 0-12: piece positions and empty squares
        planes = [board == i for i in range(-6, 7)]

        # Channel 13: current player
        planes.append(np.full((8, 8), state.player == 1))

        # Channels 14-17: castling rights
        for side in (1, -1):
            for right in state.castling_rights[side]:
                planes.append(np.full((8, 8), right))

        # Channel 18: en passant target
        en_passant = np.zeros((8, 8))

        if state.en_passant is not None:
            i, j = divmod(state.en_passant, 8)
            en_passant[i, j] = 1

        planes.append(en_passant)

        # Channel 19: normalized halfmove counter
        planes.append(
            np.full((8, 8), min(state.halfmove_clock / 150, 1))
        )

        # Channel 20: normalized repetition counter
        repetitions = state.position_history.get(
            state.position_key(), 0
        )

        planes.append(
            np.full((8, 8), min(repetitions / 5, 1))
        )

        return np.stack(planes).astype(np.float32)

    def visualize_position(self, screen, pieces, white_main):
        screen.blit(pygame.transform.scale(self.board, (screen.get_size)))
        square = screen.get_width() / 8

        for piece in pieces:
            if piece.abs == 1:
                i = piece.i + 1
            else:
                i = piece.i
            j = piece.j

            position = (i * square, j * square)
            
            if white_main:
                if piece.side == 1:
                    screen.blit(piece.white, position)
                else:
                    screen.blit(pygame.transform.flip(piece.black, False, True), position)
            else:
                if piece.side == 1:
                    screen.blit(pygame.transform.flip(piece.black, False, True), position)
                else:
                    screen.blit(piece.black, position)         

        pygame.display.flip()       

if __name__ == '__main__':
    chess=Chess()
    chess.initialization()
    chess.position_print0()
    while True:
        try:
            result = chess.player_move(chess.player)
        except EOFError:
            break
        if result in (1, -1, 0):
            print({1:'white win', -1:'black win', 0:'draw'}[result])
            break
        if result == 2:
            chess.position_print0()
        else:
            print('enter valid move')
