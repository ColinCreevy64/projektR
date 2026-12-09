Chess implementation with special moves and draw rules
======================================================
Run: python chess.py
Run targeted tests: python targeted.py
Run randomized regressions: python stress.py
No external packages. Based on chess_debugged.zip; pieces.py unchanged.

CLI notation (original five-character format):
 E2PE4        pawn move
 G1HF3        knight move (N also accepted)
 E1KG1        kingside castle (or O-O)
 E1KC1        queenside castle (or O-O-O)
 E5PD6        en passant (when eligible)
 A7PA8Q       promotion to queen
 A7PA8R       promotion to rook
 A7PA8B       promotion to bishop
 A7PA8H       promotion to knight (N accepted)
 A7PA8        defaults to queen
 claim        claim current draw in strict mode

NN interface:
 chess = Chess()  # auto threefold/50-move draws for self-play
 chess.initialization()
 mask = chess.legal_mask()
 # mask cells equal to 1 are selectable. -1 and 0 are not legal.
 # Flatten in the usual layer/row/column/slot order.

Mask layout (fixed-size 5376 slots, changed from 4672):
  pawn:   6 x 8 x 16 = 768
  rook:   8 x 8 x 14 = 896
  knight: 8 x 8 x  8 = 512
  bishop: 8 x 8 x 13 = 832
  queen:  8 x 8 x 27 = 1728
  king:   8 x 8 x 10 = 640
Pawn mask row i = board row i - 1; other rows are absolute board rows.
Pawn indices 0..3 retain prior meanings (en passant uses diagonal indices).
Promotion slots 4 + 4*direction + choice; direction 0,1,2 matches original
pawn slots and choice 0,1,2,3 represents Q,R,B,H respectively.
King slots 0..7 retain prior meanings; 8 is kingside castle, 9 queenside.
Existing local move indices preserved but flattened indices change.
turn(piece, i, j, move_index, mask, side) uses BOARD coordinates.
For NN mask rows, add 1 to pawn row before calling turn.
turn switches self.player internally. Returns 2 ongoing, +1/-1 winner,
0 draw, -2 rejected. self.result and self.draw_reason store outcome.
Do not sample the action mask after a terminal result.

Draw behavior:
 Default Chess(auto_claim_draws=True) auto-terminates on threefold repetition
 or 100 halfmoves without pawn move/capture (self-play simplification).
 Chess(auto_claim_draws=False) uses automatic fivefold/150 halfmoves and
 can_claim_draw(move=None) / claim_draw(move=None) for optional claims.
 Intended move can be a CLI string or a move-code tuple; claim does not play it.
 Repetition key includes board, side, castling rights and only legally
 capturable en passant targets. Initial board is counted.
 Checkmate takes priority over automatic draw thresholds.
 Dead position: detects K/K, K+B/K, K+N/K, only same-color-square bishops,
 and proves some permanently frozen pawn-wall positions by exploring legal
 king-only continuations. Not an exhaustive dead-position solver for arbitrary
 blocked positions with other pieces; conservative to avoid false draws.
 No clock-based time forfeits, mutual draw offers, or resignations.

Validation: 30 randomized games / 4823 executed moves, including 29 promotions,
19 castles, 10 en passant captures. Independent validator compares complete
legal move sets (including promotion choices) and board states on every turn.
Targeted tests cover both colors of castling and en passant, four promotions
with and without capture, irreversible rights, illegal castle through check,
en passant exposing king, draw claims, repetition, draw clocks, material,
locked pawn wall, and checkmate priority.
