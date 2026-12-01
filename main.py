# Checkers engine: iterative-deepening negamax + transposition table +
# endgame material evaluation. Move ordering: captures, then promotions,
# then advancement. Fixed node budget per move, no clock, no
# randomness: the same position always gets the same move. MIT, see LICENSE.
import json,os,sys,urllib.request as R
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
S=[];J=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;s=[];j=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  a=r+dr;b=f+df
  if 0<=a<8 and 0<=b<8:s.append((dr,a*4+b//2))
  a=r+2*dr;b=f+2*df
  if 0<=a<8 and 0<=b<8:j.append((dr,(r+dr)*4+(f+df)//2,a*4+b//2))
 S.append(s);J.append(j)
def nm(i):
 r=i//4;return chr(97+(i%4)*2+r%2)+str(r+1)
def jp(b,i,p,s,pa,ca,out):
 n=0
 for dr,m,l in J[i]:
  if p=='b' and dr<0:continue
  if p=='w' and dr>0:continue
  q=b[m]
  if q!='.' and q.lower()!=s and b[l]=='.':
   n=1;c=b[:];c[m]='.';c[l]=p;c[i]='.'
   if(p=='b' and l>27)or(p=='w' and l<4):out.append((pa+(l,),ca+(m,)))
   else:jp(c,l,p,s,pa+(l,),ca+(m,),out)
 if ca and not n:out.append((pa,ca))
def gen(b,s):
 o=[]
 for i,p in enumerate(b):
  if p!='.' and p.lower()==s:jp(b,i,p,s,(i,),(),o)
 if o:return o
 for i,p in enumerate(b):
  if p=='.' or p.lower()!=s:continue
  for dr,l in S[i]:
   if p=='b' and dr<0:continue
   if p=='w' and dr>0:continue
   if b[l]=='.':o.append(((i,l),()))
 return o
def ap(b,m):
 c=b[:];p=c[m[0][0]];c[m[0][0]]='.'
 for x in m[1]:c[x]='.'
 l=m[0][-1];c[l]=p.upper() if(p=='b' and l>27)or(p=='w' and l<4)else p
 return c
def ev(b,s):
 m=0;n=0
 for i,p in enumerate(b):
  if p=='.':continue
  n+=1;r=i//4;f=(i%4)*2+r%2
  if p=='b':m+=100+3*r+6*(r<1)
  elif p=='w':m-=100+3*(7-r)+6*(r>6)
  elif p=='B':m+=200+max(0,4-abs(r-3)-abs(f-3))
  else:m-=200+max(0,4-abs(r-3)-abs(f-3))
 if n<=8:m+=m*(8-n)//8
 return m if s=='b' else -m
T={};N=[0];L=15000
class C(Exception):pass
def qs(b,s,a,be):
 N[0]+=1
 if N[0]>L:raise C
 v=ev(b,s)
 if v>=be:return be
 if v>a:a=v
 for m in gen(b,s):
  if not m[1]:return a
  v=-qs(ap(b,m),'w' if s=='b' else 'b',-be,-a)
  if v>=be:return be
  if v>a:a=v
 return a
def sr(b,s,d,a,be,pl):
 N[0]+=1
 if N[0]>L:raise C
 ms=gen(b,s)
 if not ms:return -9999+pl
 if d<=0:return qs(b,s,a,be) if ms[0][1] else ev(b,s)+3*len(ms)
 o='w' if s=='b' else 'b';k=(tuple(b),s,d);e=T.get(k)
 if e and(e[1]==0 or(e[1]==1 and e[0]>=be)or(e[1]==2 and e[0]<=a)):return e[0]
 ms.sort(key=lambda m:(-len(m[1]),-(m[0][-1]>27) if s=='b' else -(m[0][-1]<4),-(m[0][-1]//4) if s=='b' else m[0][-1]//4))
 if e and e[2] in ms:ms.remove(e[2]);ms.insert(0,e[2])
 a0=a;bv=-99999;bm=None
 for m in ms:
  v=-sr(ap(b,m),o,d-1,-be,-a,pl+1)
  if v>bv:bv=v;bm=m
  if v>a:a=v
  if a>=be:break
 T[k]=(bv,0 if a0<bv<be else 1 if bv>=be else 2,bm)
 return bv
def best(b,s,legal):
 ms=gen(b,s)
 if len(ms)==1:return ''.join(nm(x) for x in ms[0][0])
 ms.sort(key=lambda m:(-len(m[1]),-(m[0][-1]>27) if s=='b' else -(m[0][-1]<4),-(m[0][-1]//4) if s=='b' else m[0][-1]//4))
 N[0]=0;ch=ms[0];o='w' if s=='b' else 'b'
 for d in(2,4,6,8,10):
  try:
   bv=-99999;bm=None;a=-99999
   for m in ms:
    v=-sr(ap(b,m),o,d-1,-99999,-a,1)
    if v>bv:bv=v;bm=m
    if v>a:a=v
   ch=bm
  except C:break
 t=''.join(nm(x) for x in ch[0])
 return t if t in legal else legal[0]
def post(p,y):
 q=R.Request(E+p,data=json.dumps(y).encode(),headers={"content-type":"application/json"})
 with R.urlopen(q) as r:return json.load(r)
if __name__=='__main__':
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  T.clear()
  while g["status"]=="your_move":
   z=g["position"].split();b=list(z[0]);s=z[1]
   g=post("/move",{"game":g["game"],"move":best(b,s,g["legal_moves"])})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
