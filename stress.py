import random
from chess import Chess
D=[(a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b]
N=[(a,b) for a in (-2,-1,1,2) for b in (-2,-1,1,2) if abs(a)+abs(b)==3]
def pseudo(b,s,attack=False):
 for f,p in enumerate(b):
  if p*s<=0:continue
  r,c=divmod(f,8); k=abs(p)
  ds=N if k==3 else [(-s,-1),(-s,1)] if k==1 and attack else [(-s,0),(-s,-1),(-s,1),(-2*s,0)] if k==1 else [d for d in D if (k!=2 or 0 in d) and (k!=4 or 0 not in d)]
  for a,z in ds:
   for n in range(1,8 if k in (2,4,5) else 2):
    x,y=r+a*n,c+z*n
    if not(0<=x<8 and 0<=y<8):break
    t=x*8+y;q=b[t]
    if k==1 and not attack:
     if z and q*s>=0:break
     if not z and (q or (abs(a)==2 and (r!=(6 if s==1 else 1) or b[(r-s)*8+c]))):break
    if attack or q*s<=0:yield f,t
    if q:break
def check(b,s):return any(t==b.index(6*s) for f,t in pseudo(b,-s,True))

def legal(b,s,rights,ep):
 for f,t in pseudo(b,s):
  if abs(b[t])==6:continue
  c=b.copy();c[t]=c[f];c[f]=0
  if not check(c,s):
   for prom in (5,2,4,3) if abs(b[f])==1 and t//8 in (0,7) else (0,):
    trial=c.copy()
    if prom:trial[t]=prom*s
    yield (f,t,prom),trial
 if ep is not None:
  r,c=divmod(ep,8)
  for j in (c-1,c+1):
   if 0<=j<8 and 0<=r+s<8:
    f=(r+s)*8+j
    if b[f]==s and b[ep+8*s]==-s and b[ep]==0:
     trial=b.copy();trial[f]=0;trial[ep+8*s]=0;trial[ep]=s
     if not check(trial,s):yield (f,ep,0),trial
 home=56 if s==1 else 0;f=home+4
 for idx,step in enumerate((1,-1)):
  corner=home+(7 if step==1 else 0)
  t=f+2*step
  if not rights[s][idx] or b[f]!=6*s or b[corner]!=2*s or any(b[x] for x in range(min(f,corner)+1,max(f,corner))) or check(b,s):continue
  trial=b.copy();trial[f]=0;trial[f+step]=6*s
  if check(trial,s):continue
  trial[f+step]=2*s;trial[corner]=0;trial[t]=6*s
  if not check(trial,s):yield (f,t,0),trial
def actual(c,mask):
 return {(p.i*8+p.j,t,c.PROMOTIONS[(i-4)%4] if p.abs==1 and i>=4 else 0):(p.abs-1,p.i,p.j,i) for p in c.pieces if p.side==c.player for i,t in enumerate(p.attacking) if mask[p.abs-1][p.i-1 if p.abs==1 else p.i][p.j][i]==1}
def run(games=30,limit=180):
 rng=random.Random(921); count=0; specials=[0,0,0]
 for g in range(games):
  c=Chess();c.initialization()
  rights={1:[True,True],-1:[True,True]};ep=None
  for ply in range(limit):
   s=c.player;b=c.board0.copy()
   before=[(p.i,p.j,p.attacking.copy(),p.valid_moves.copy()) for p in c.pieces]
   mask=c.legal_mask();a=actual(c,mask);ref=dict(legal(b,s,rights,ep))
   assert set(a)==set(ref),(g,ply,set(a)-set(ref),set(ref)-set(a))
   assert before==[(p.i,p.j,p.attacking,p.valid_moves) for p in c.pieces] and b==c.board0
   assert sum(len(cell) for layer in mask for row in layer for cell in row)==5376
   if not a:break
   # Favor special moves when available to exercise all new paths.
   special=[m for m in a if m[2] or (abs(b[m[0]])==6 and abs(m[1]-m[0])==2) or (abs(b[m[0]])==1 and m[1]==ep)]
   m=rng.choice(sorted(special or a));f,t,prom=m
   specials[0]+=bool(prom);specials[1]+=abs(b[f])==6 and abs(t-f)==2;specials[2]+=abs(b[f])==1 and t==ep
   if abs(b[f])==6:rights[s]=[False,False]
   for side in (1,-1):
    for idx,corner in enumerate((63,56) if side==1 else (7,0)):
     if (f==corner and b[f]==2*side) or (t==corner and b[t]==2*side):rights[side][idx]=False
   ep=(f+t)//2 if abs(b[f])==1 and abs(t-f)==16 else None
   result=c.turn(*a[m],mask,s);count+=1
   b=ref[m]
   assert c.board0==b and c.board1==[-x for x in b[::-1]]
   assert c.castling_rights==rights and c.en_passant==ep
   assert sorted((p.i*8+p.j,p.side*p.abs) for p in c.pieces)==[(i,x) for i,x in enumerate(b) if x]
   nxt=list(legal(b,-s,rights,ep))
   if not nxt:assert result==(s if check(b,-s) else 0)
   elif result!=2:assert result==0 and c.draw_reason
   if result!=2:break
 print('games',games,'moves',count,'promotions/castles/ep',specials)
if __name__=='__main__':run()
