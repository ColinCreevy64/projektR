from chess import Chess
import pieces as P

def setup(items,side=1,rights=None,ep=None,auto=True):
 c=Chess(auto); c.player=side;c.castling_rights=rights or {1:[False,False],-1:[False,False]};c.en_passant=ep
 for cls,sq,s in items:
  p=cls(8-int(sq[1]),ord(sq[0])-97,s);c.pieces.append(p);c.board0[p.i*8+p.j]=p.abs*s
 c.board1=[-v for v in c.board0[::-1]];c.refresh_moves();c.record_position()
 return c

def move(c,m):
 code=c.move_to_code(m)
 return c.turn(*code,c.legal_mask(),c.player) if code else -2

def allowed(c,m):
 code=c.move_to_code(m)
 return bool(code and c.simulate_move(code[0],code[1]-(code[0]==0),code[2],code[3],c.player))

def test():
 k=[(P.King,'e1',1),(P.King,'e8',-1)]
 for side in (1,-1):
  rank='1' if side==1 else '8'
  for castle,dest,rookdest in [('O-O',6,5),('O-O-O',2,3)]:
   c=setup(k+[(P.Rook,'a'+rank,side),(P.Rook,'h'+rank,side)],side,{1:[True,True],-1:[True,True]})
   assert move(c,castle)==2
   home=56 if side==1 else 0
   assert c.board0[home+dest]==6*side and c.board0[home+rookdest]==2*side
   assert c.castling_rights[side]==[False,False]
 for sq in ('e4','f4','g4'):
  c=setup(k+[(P.Rook,'h1',1),(P.Rook,sq,-1)],rights={1:[True,True],-1:[False,False]})
  assert not allowed(c,'O-O'),sq
 c=setup(k+[(P.Rook,'h1',1),(P.Knight,'f1',1)],rights={1:[True,True],-1:[False,False]});assert not allowed(c,'O-O')
 c=setup(k+[(P.Rook,'h1',1),(P.Rook,'a8',-1)],rights={1:[True,False],-1:[False,False]})
 for m in ['H1RH2','A8RA7','H2RH1','A7RA8']:assert move(c,m)==2
 assert not allowed(c,'O-O')
 c=setup(k+[(P.Rook,'h1',1),(P.Rook,'h8',-1)],rights={1:[True,False],-1:[True,False]});assert move(c,'H1RH8')==2;assert c.castling_rights=={1:[False,False],-1:[False,False]}
 c=Chess();c.initialization()
 for m in ['E2PE4','A7PA6','E4PE5','D7PD5']:assert move(c,m)==2
 assert move(c,'E5PD6')==2 and c.board0[27]==0 and c.board0[19]==1
 c=Chess();c.initialization()
 for m in ['A2PA3','E7PE5','A3PA4','E5PE4','D2PD4']:assert move(c,m)==2
 assert move(c,'E4PD3')==2 and c.board0[35]==0 and c.board0[43]==-1
 c=setup([(P.King,'e1',1),(P.King,'a8',-1),(P.Pawn,'e5',1),(P.Pawn,'d5',-1),(P.Rook,'e8',-1)],ep=19)
 assert not allowed(c,'E5PD6');assert c.position_key()[-1] is None
 c=setup(k+[(P.Pawn,'e5',1),(P.Pawn,'d5',-1)],ep=19)
 assert c.position_key()[-1]==19
 assert move(c,'E1KF1')==2 and c.en_passant is None
 for side in (1,-1):
  for name,kind in [('Q',5),('R',2),('B',4),('H',3)]:
   source,target=('a7','a8') if side==1 else ('a2','a1')
   c=setup(k+[(P.Pawn,source,side)],side)
   m=source+'P'+target+name; code=c.move_to_code(m);assert c.code_to_move(*code)==m.upper()
   assert move(c,m)!=-2 and c.board0[(8-int(target[1]))*8]==kind*side
   assert all(p.abs!=1 for p in c.pieces)
   assert c.halfmove_clock==0
   c=setup(k+[(P.Pawn,source,side),(P.Rook,('b8' if side==1 else 'b1'),-side)],side)
   assert move(c,source+'Pb'+target[1]+name)!=-2
   assert c.board0[(8-int(target[1]))*8+1]==kind*side
 for auto,rounds in [(True,2),(False,4)]:
  c=Chess(auto);c.initialization()
  for i in range(rounds):
   for m in ['G1HF3','G8HF6','F3HG1','F6HG8']:r=move(c,m)
   if i==1 and not auto:assert r==2 and c.can_claim_draw()
  assert r==0 and c.draw_reason==('threefold repetition' if auto else 'fivefold repetition')
 c=Chess(False);c.initialization()
 for m in ['G1HF3','G8HF6','F3HG1','F6HG8','G1HF3','G8HF6','F3HG1']:assert move(c,m)==2
 assert c.can_claim_draw('F6HG8') and c.claim_draw('F6HG8')
 for auto,threshold in [(True,100),(False,150)]:
  c=Chess(auto);c.initialization();c.halfmove_clock=threshold-1
  assert move(c,'G1HF3')==0 and c.halfmove_clock==threshold
 c=Chess(False);c.initialization();c.halfmove_clock=99
 assert c.can_claim_draw('G1HF3') and not c.can_claim_draw('E2PE4')
 assert move(c,'E2PE4')==2 and c.halfmove_clock==0
 c=setup(k+[(P.Rook,'a1',1),(P.Rook,'a8',-1)]);c.halfmove_clock=99;assert move(c,'A1RA8')==2 and c.halfmove_clock==0
 for extra in [[],[(P.Bishop,'c1',1)],[(P.Knight,'b1',1)],[(P.Bishop,'c1',1),(P.Bishop,'f8',-1)]]:
  c=setup(k+extra);assert c.dead_position(),extra
 c=setup(k+[(P.Knight,'b1',1),(P.Knight,'g1',1)]);assert not c.dead_position()
 c=setup([(P.King,'a1',1),(P.King,'h8',-1)]+[(P.Pawn,chr(97+i)+str(4 if i%2==0 else 3),1) for i in range(8)]+[(P.Pawn,chr(97+i)+str(5 if i%2==0 else 4),-1) for i in range(8)])
 assert c.dead_position()
 c=Chess(False);c.initialization()
 for m in ['F2PF3','E7PE5','G2PG4']:assert move(c,m)==2
 c.halfmove_clock=149;assert move(c,'D8QH4')==-1
 print('All targeted tests passed')
if __name__=='__main__':test()
