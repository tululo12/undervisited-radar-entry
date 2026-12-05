import os,sys,json,math
from bisect import bisect_left as BL
E=math.exp;L=math.log;SQ=math.sqrt
def C(x,a,b): return min(max(x,a),b)
def LG(x): return L(x if x>0 else 1e-12)
def MD(v):
 if not v: return 0.
 s=sorted(v);n=len(s);m=n//2
 return s[m] if n%2 else (s[m-1]+s[m])*.5
def PS(v):
 if not v: return 0.
 m=sum(v)/len(v);return SQ(sum((x-m)**2 for x in v)/len(v))
def SP(p):
 if len(p)<2: return (0.,p[0][1] if p else 0.)
 n=len(p);mx=sum(x for x,y in p)/n;my=sum(y for x,y in p)/n
 d=sum((x-mx)**2 for x,y in p);s=sum((x-mx)*(y-my) for x,y in p)/d if d else 0.
 return (s,my-s*mx)
def FT(p):
 s,b=SP(p)
 if len(p)<3: return (s,b,0.,.5,.5)
 n=len(p);mx=sum(x for x,y in p)/n;my=sum(y for x,y in p)/n
 sr=sum((y-(b+s*x))**2 for x,y in p);st=sum((y-my)**2 for x,y in p)
 r=1-sr/st if st else 0.;e=SQ(sr/max(1,n-2));dx=sum((x-mx)**2 for x,y in p)
 return (s,b,r,e,e/SQ(dx) if dx else .5)
def PF(l,s,p,g):
 c=l;f=0.;a=E(s+p);b=E(p)
 for t in range(30):
  c*=a if t<g else b;f+=c
 return f
def SG(z): return 1/(1+E(-C(z,-30,30)))
def NM(x): return float(x) if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) else None
def N0(x):
 v=NM(x);return v if v is not None else 0.
sF='1 11 1 0 4 0 9 0 0 0 0 0 0 0 0 1 19 1 0 0 0 2 0 0 0 0 0 0 0 0 1 19 1 0 0 0 3 0 0 0 0 0 0 0 0 1 19 1 0 0 0 3 0 0 0 0 0 0 0 0 1 19 1 0 0 0 3 0 0 0 0 0 0 0 0 2 2 0 9 23 0 0 0 0 0 0 0 0 0 0 2 2 0 9 23 0 0 0 0 0 0 0 0 0 0 2 4 0 27 8 0 0 0 0 0 0 0 0 0 0 2 5 0 0 8 0 0 0 0 0 0 0 0 0 0 2 8 0 3 26 0 0 0 0 0 0 0 0 0 0 2 8 0 9 26 0 0 0 0 0 0 0 0 0 0 2 8 0 9 26 0 0 0 0 0 0 0 0 0 0 2 8 0 17 26 0 0 0 0 0 0 0 0 0 0 2 8 0 22 1 0 0 0 0 0 0 0 0 0 0 2 8 0 24 1 0 0 0 0 0 0 0 0 0 0 2 8 0 24 1 0 0 0 0 0 0 0 0 0 0 2 8 0 25 4 0 0 0 0 0 0 0 0 0 0 2 8 0 25 4 0 0 0 0 0 0 0 0 0 0 2 8 0 28 1 0 0 0 0 0 0 0 0 0 0 2 10 0 26 1 0 0 0 0 0 0 0 0 0 0 2 14 0 16 9 0 0 0 0 0 0 0 0 0 0 3 3 2 4 4 0 0 0 0 0 0 0 0 0 0 3 3 2 4 4 0 0 0 0 0 0 0 0 0 0 3 10 2 17 0 0 0 0 0 0 0 0 0 0 0 3 10 2 17 0 0 0 0 0 0 0 0 0 0 0 3 10 2 17 0 0 0 0 0 0 0 0 0 0 0 3 12 2 19 0 0 0 0 0 0 0 0 0 0 0 3 12 2 19 0 0 0 0 0 0 0 0 0 0 0 4 18 9 0 14 8 29 0 0 0 0 0 0 0 0 4 18 19 0 14 6 12 0 0 0 0 0 0 0 0 4 27 4 0 14 30 10 0 0 0 0 0 0 0 0 4 27 9 0 14 8 2 0 0 0 0 0 0 0 0 4 27 16 0 14 6 12 0 0 0 0 0 0 0 0 4 27 19 0 14 6 12 0 0 0 0 0 0 0 0 5 0 2 0 0 8 0 0 0 0 0 0 0 0 0 5 0 3 0 0 12 2 0 0 0 0 0 0 0 0 5 0 3 0 0 12 2 0 0 0 0 0 0 0 0 5 0 6 0 0 0 2 0 0 0 0 0 0 0 0 5 0 6 0 0 0 3 0 0 0 0 0 0 0 0 5 0 10 0 0 1 1 0 0 0 0 0 0 0 0 5 0 10 0 0 30 1 0 0 0 0 0 0 0 0 5 0 21 0 0 13 3 0 0 0 0 0 0 0 0 5 0 21 0 0 29 6 0 0 0 0 0 0 0 0 5 5 8 0 4 6 2 0 0 0 0 0 0 0 0 5 12 1 16 4 14 6 0 0 0 0 0 0 0 0 5 12 1 16 24 14 13 0 0 0 0 0 0 0 0 5 18 1 0 4 10 6 0 0 0 0 0 0 0 0 5 25 14 16 22 14 9 0 0 0 0 0 0 0 0 5 25 14 16 24 21 6 0 0 0 0 0 0 0 0 6 0 1 0 0 11 1 0 0 0 0 0 0 0 0 6 0 1 0 0 11 3 0 0 0 0 0 0 0 0 6 0 3 0 0 3 2 0 0 0 0 0 0 0 0 6 0 3 0 0 3 2 0 0 0 0 0 0 0 0 6 0 3 0 0 3 2 0 0 0 0 0 0 0 0 6 0 4 0 0 30 10 0 0 0 0 0 0 0 0 6 13 26 10 0 0 19 0 0 0 0 0 0 0 0 8 28 16 3 31 6 16 0 0 0 0 0 0 0 0 9 6 28 16 16 11 7 0 0 0 0 0 0 0 0 9 6 28 24 14 11 7 0 0 0 0 0 0 0 0 10 17 0 29 4 0 0 0 0 0 0 0 0 0 0 13 7 11 0 1 9 0 0 0 0 0 0 0 0 0 13 7 11 0 3 9 0 0 0 0 0 0 0 0 0 13 7 11 0 12 17 0 0 0 0 0 0 0 0 0 13 7 11 0 12 17 0 0 0 0 0 0 0 0 0 13 7 20 0 3 6 6 0 0 0 0 0 0 0 0 13 7 20 0 20 6 6 0 0 0 0 0 0 0 0 15 4 0 6 23 0 0 0 0 0 0 0 0 0 0 15 5 0 0 1 0 0 0 0 0 0 0 0 0 0 15 5 0 0 1 0 0 0 0 0 0 0 0 0 0 15 5 0 0 4 0 0 0 0 0 0 0 0 0 0 15 13 7 5 5 0 1 0 0 0 0 0 0 0 0 15 13 7 7 5 1 12 0 0 0 0 0 0 0 0 15 13 7 22 5 0 5 0 0 0 0 0 0 0 0 15 13 16 24 20 0 20 0 0 0 0 0 0 0 0 15 13 20 4 6 10 7 0 0 0 0 0 0 0 0 15 18 0 11 1 0 0 0 0 0 0 0 0 0 0 15 18 15 11 9 20 0 0 0 0 0 0 0 0 0 17 29 18 22 25 0 8 0 0 0 0 0 0 0 0 18 11 4 10 0 18 9 0 0 0 0 0 0 0 0 18 11 7 2 0 0 1 0 0 0 0 0 0 0 0 18 11 7 17 0 0 5 0 0 0 0 0 0 0 0 21 1 21 23 0 7 4 0 0 0 0 0 0 0 0 21 1 21 23 0 7 4 0 0 0 0 0 0 0 0 21 1 21 23 0 7 9 0 0 0 0 0 0 0 0 22 17 1 3 7 0 0 0 0 0 0 0 0 0 0 22 19 1 12 12 0 0 0 0 0 0 0 0 0 0 22 24 1 20 23 0 0 0 0 0 0 0 0 0 0 22 24 1 20 23 0 0 0 0 0 0 0 0 0 0 22 25 1 25 17 0 0 0 0 0 0 0 0 0 0 26 25 9 0 18 2 10 0 0 0 0 0 0 0 0'
sT='0 2 1 0 5 0 6 0 0 0 0 0 0 0 0 0 1 1 0 0 0 0 0 0 0 0 0 0 0 0 0 1 1 0 0 0 1 0 0 0 0 0 0 0 0 0 1 1 0 0 0 1 0 0 0 0 0 0 0 0 0 1 1 0 0 0 2 0 0 0 0 0 0 0 0 7 6 0 8 1 0 0 0 0 0 0 0 0 0 0 7 6 0 8 1 0 0 0 0 0 0 0 0 0 0 7 0 0 0 3 0 0 0 0 0 0 0 0 0 0 7 0 0 0 1 0 0 0 0 0 0 0 0 0 0 7 3 0 2 1 0 0 0 0 0 0 0 0 0 0 7 3 0 8 1 0 0 0 0 0 0 0 0 0 0 7 3 0 8 1 0 0 0 0 0 0 0 0 0 0 7 3 0 1 1 0 0 0 0 0 0 0 0 0 0 7 1 0 1 9 0 0 0 0 0 0 0 0 0 0 7 1 0 1 9 0 0 0 0 0 0 0 0 0 0 7 1 0 1 9 0 0 0 0 0 0 0 0 0 0 7 1 0 5 2 0 0 0 0 0 0 0 0 0 0 7 1 0 5 2 0 0 0 0 0 0 0 0 0 0 7 1 0 1 9 0 0 0 0 0 0 0 0 0 0 7 1 0 0 8 0 0 0 0 0 0 0 0 0 0 7 1 0 3 4 0 0 0 0 0 0 0 0 0 0 3 2 4 6 1 0 0 0 0 0 0 0 0 0 0 3 2 4 6 1 0 0 0 0 0 0 0 0 0 0 3 5 4 2 0 0 0 0 0 0 0 0 0 0 0 3 5 4 3 0 0 0 0 0 0 0 0 0 0 0 3 5 4 3 0 0 0 0 0 0 0 0 0 0 0 3 3 4 0 0 0 0 0 0 0 0 0 0 0 0 3 3 4 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 5 0 2 0 0 0 0 0 0 0 0 0 3 0 0 5 4 1 0 0 0 0 0 0 0 0 0 0 7 0 5 0 3 0 0 0 0 0 0 0 0 0 0 2 0 5 0 1 0 0 0 0 0 0 0 0 0 0 1 0 5 5 1 0 0 0 0 0 0 0 0 0 0 0 0 5 4 1 0 0 0 0 0 0 0 0 0 0 7 0 0 1 0 0 0 0 0 0 0 0 0 0 0 3 0 0 3 2 0 0 0 0 0 0 0 0 0 0 3 0 0 3 2 0 0 0 0 0 0 0 0 0 0 0 0 0 0 7 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 1 0 0 5 8 0 0 0 0 0 0 0 0 0 0 1 0 0 0 8 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 2 0 1 0 3 1 7 0 0 0 0 0 0 0 0 2 1 7 1 3 3 0 0 0 0 0 0 0 0 0 2 1 7 1 4 3 3 0 0 0 0 0 0 0 0 2 0 4 0 3 4 0 0 0 0 0 0 0 0 0 2 3 2 1 0 0 1 0 0 0 0 0 0 0 0 2 3 2 1 3 2 1 0 0 0 0 0 0 0 0 0 0 0 0 0 2 1 0 0 0 0 0 0 0 0 0 0 0 0 0 2 3 0 0 0 0 0 0 0 0 0 0 3 0 0 2 3 0 0 0 0 0 0 0 0 0 0 3 0 0 2 3 0 0 0 0 0 0 0 0 0 0 3 0 0 2 3 0 0 0 0 0 0 0 0 0 0 7 0 0 1 3 0 0 0 0 0 0 0 0 3 1 0 2 0 0 0 0 0 0 0 0 0 0 0 1 1 0 2 0 5 1 0 0 0 0 0 0 0 0 8 3 0 3 1 1 2 0 0 0 0 0 0 0 0 8 2 0 5 4 1 2 0 0 0 0 0 0 0 0 5 3 0 0 0 0 0 0 0 0 0 0 0 0 0 4 0 0 0 5 3 0 0 0 0 0 0 0 0 0 4 0 0 0 3 3 0 0 0 0 0 0 0 0 0 4 0 0 0 0 4 0 0 0 0 0 0 0 0 0 4 0 0 0 0 4 0 0 0 0 0 0 0 0 0 2 0 3 0 3 6 3 0 0 0 0 0 0 0 0 2 0 3 0 1 6 3 0 0 0 0 0 0 0 0 3 8 0 3 2 0 0 0 0 0 0 0 0 0 0 3 0 0 0 4 0 0 0 0 0 0 0 0 0 0 3 0 0 0 4 0 0 0 0 0 0 0 0 0 0 3 0 0 0 8 0 0 0 0 0 0 0 0 0 0 0 2 1 1 3 0 2 0 0 0 0 0 0 0 0 1 2 3 0 3 6 1 0 0 0 0 0 0 0 0 1 2 1 1 3 0 2 0 0 0 0 0 0 0 0 2 2 2 2 3 0 0 0 0 0 0 0 0 0 0 0 2 1 4 5 4 1 0 0 0 0 0 0 0 0 3 0 0 0 10 0 0 0 0 0 0 0 0 0 0 0 0 3 0 5 1 0 0 0 0 0 0 0 0 0 1 1 1 0 4 0 2 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 8 0 0 5 0 0 0 0 0 0 0 0 0 0 0 5 0 0 0 0 0 0 0 0 0 0 0 0 3 1 3 0 4 2 0 0 0 0 0 0 0 0 0 3 1 3 0 4 2 0 0 0 0 0 0 0 0 0 3 1 3 0 4 7 0 0 0 0 0 0 0 0 1 1 11 0 0 0 0 0 0 0 0 0 0 0 0 1 0 11 2 1 0 0 0 0 0 0 0 0 0 0 1 0 11 2 0 0 0 0 0 0 0 0 0 0 0 1 0 11 2 0 0 0 0 0 0 0 0 0 0 0 1 1 11 0 0 0 0 0 0 0 0 0 0 0 0 0 2 2 0 2 5 5 0 0 0 0 0 0 0 0'
sV='0 0 0 -7 0 10 0 0 0 -1 4 0 0 3 -2 0 0 0 -7 2 10 0 0 0 0 0 0 0 5 -1 0 0 0 -8 3 13 0 0 0 0 0 0 0 -2 3 0 0 0 -6 2 8 0 0 0 0 0 0 0 -2 2 0 0 0 -7 3 12 0 0 0 0 0 0 0 -2 3 0 0 -6 0 0 0 0 -1 4 16 -4 0 0 0 0 0 0 -6 0 0 0 0 -1 5 17 -4 0 0 0 0 0 0 -8 0 0 0 0 -8 4 2 16 0 0 0 0 0 0 -8 -7 0 0 0 0 0 -2 6 0 0 0 0 0 0 -7 0 0 0 0 -2 3 -2 14 0 0 0 0 0 0 -7 0 0 0 0 -1 5 -2 16 0 0 0 0 0 0 -7 0 0 0 0 -1 6 -3 17 0 0 0 0 0 0 -7 0 0 0 0 -4 1 -2 13 0 0 0 0 0 0 -6 0 0 0 0 -4 0 5 -1 0 0 0 0 0 0 -7 0 0 0 0 1 -5 6 -1 0 0 0 0 0 0 -6 0 0 0 0 1 -5 6 -1 0 0 0 0 0 0 -7 0 0 0 0 -4 3 -3 5 0 0 0 0 0 0 -6 0 0 0 0 -3 2 -3 3 0 0 0 0 0 0 -6 0 0 0 0 0 -5 5 -1 0 0 0 0 0 0 -5 0 0 0 0 -5 7 1 -4 0 0 0 0 0 0 -8 0 0 0 0 -8 3 10 1 0 0 0 0 0 0 0 0 0 -7 1 1 -6 -3 6 0 0 0 0 0 0 0 0 0 -7 1 1 -5 -3 5 0 0 0 0 0 0 0 0 6 -7 1 -4 1 0 0 0 0 0 0 0 0 0 0 6 -7 1 -4 1 0 0 0 0 0 0 0 0 0 0 7 -8 1 -5 2 0 0 0 0 0 0 0 0 0 0 6 -7 1 2 -3 0 0 0 0 0 0 0 0 0 0 7 -8 1 2 -3 0 0 0 0 0 0 0 0 0 -7 0 0 0 0 0 4 -3 -4 9 4 -1 0 0 0 -7 0 0 0 0 0 5 -4 -2 7 -8 2 0 0 0 -7 0 0 0 0 0 5 -3 -6 3 -7 2 0 0 0 -7 0 0 0 0 0 4 -3 -5 8 -2 2 0 0 0 -7 0 0 0 0 0 5 -4 -2 9 -5 3 0 0 0 -8 0 0 0 0 0 5 -4 -3 8 -8 3 0 -8 0 0 0 0 -7 0 0 0 0 -2 5 0 0 0 -7 0 0 0 0 0 0 0 0 0 0 8 -8 0 0 -6 0 0 0 0 0 0 0 0 0 0 8 -8 0 0 -7 0 0 0 -7 0 0 0 0 0 0 0 3 -7 0 -7 0 0 0 -7 0 0 0 0 0 0 0 2 -7 0 -6 0 0 0 0 0 0 0 0 0 -3 8 1 -4 0 -5 0 0 0 0 0 0 0 0 0 -5 7 1 -4 0 -7 0 0 0 0 0 0 0 0 0 1 -8 3 -7 0 -7 0 0 0 0 0 0 0 0 0 -7 2 -6 3 0 0 0 -8 0 0 0 0 0 -8 3 -7 2 10 -6 0 0 0 0 0 0 0 -4 -9 -6 11 -6 9 -5 17 0 0 0 0 0 0 0 -4 -9 12 -6 -6 10 21 -2 0 0 0 -9 0 0 0 0 0 -8 3 -3 9 -5 12 0 0 0 0 0 0 0 -3 -9 -6 11 2 -7 21 6 0 0 0 0 0 0 0 -4 -9 13 -7 -7 2 -2 12 0 -6 0 0 0 0 0 0 0 0 0 -7 2 9 0 0 -7 0 0 0 0 0 0 0 0 0 -7 3 2 -7 0 -7 0 0 0 0 0 0 0 0 0 -1 6 -9 1 0 -6 0 0 0 0 0 0 0 0 0 -1 5 -8 1 0 -5 0 0 0 0 0 0 0 0 0 -1 4 -7 1 0 -6 0 0 0 0 0 0 0 0 0 4 -1 -7 3 0 0 0 0 -8 -7 0 9 -3 0 0 0 0 9 0 0 0 0 0 0 0 0 -3 7 2 -9 -7 3 11 0 0 0 0 0 0 0 0 -6 4 7 -3 1 -7 -3 11 0 0 0 0 0 0 0 -7 2 3 -6 1 -6 -3 10 0 0 6 0 0 0 0 5 -7 -6 3 0 0 0 0 0 0 0 -8 0 0 -8 0 0 0 8 5 -4 0 0 0 0 0 -7 0 0 -8 0 0 4 -7 5 -4 0 0 0 0 0 -8 0 0 -8 0 0 19 3 5 -4 0 0 0 0 0 -7 0 0 -8 0 0 16 2 5 -3 0 0 0 0 0 -8 0 0 0 0 0 12 -5 -9 0 -7 8 0 0 0 -7 0 0 0 0 0 0 11 -9 1 -7 8 0 0 6 0 0 0 0 -4 3 1 -9 0 0 0 0 0 0 8 -8 0 0 0 0 0 -4 3 0 0 0 0 0 0 9 -8 0 0 0 0 0 -4 3 0 0 0 0 0 0 8 -8 0 0 0 0 0 2 -8 0 0 0 0 0 0 0 0 0 -6 0 -7 8 -8 -2 0 0 0 22 0 0 0 0 0 0 0 -7 11 -9 -3 -5 5 9 37 0 0 0 0 0 -5 0 -1 26 -9 -3 0 0 9 54 0 0 0 0 0 -4 0 33 -1 -9 -4 0 0 8 126 0 0 0 0 0 0 0 -5 12 -9 -4 -4 14 -5 30 0 0 11 0 0 0 0 1 -8 -1 12 0 0 0 0 0 0 0 0 0 0 23 -1 -9 7 -7 -5 12 0 0 0 0 0 0 0 -7 0 -3 10 -9 2 0 0 0 9 0 0 0 0 -8 0 0 -3 5 0 0 -8 4 17 3 0 0 0 0 -9 -8 0 5 -3 0 0 0 0 0 9 0 0 0 0 -9 -8 0 5 -3 0 0 0 0 -7 7 0 0 0 0 5 0 0 -7 3 0 0 16 -2 -4 2 0 0 0 0 5 0 0 -7 3 0 0 17 -2 -4 2 0 0 0 0 4 0 0 -7 3 0 0 13 -2 -1 3 0 0 0 0 0 -7 2 8 -5 -6 3 0 0 0 0 0 0 0 0 0 -6 1 3 -7 -7 2 0 0 0 0 0 0 0 0 0 -7 2 -4 9 -5 1 0 0 0 0 0 0 0 0 0 -6 2 -4 7 -5 1 0 0 0 0 0 0 0 0 0 -6 2 -5 13 -5 1 0 0 0 0 0 0 0 -8 0 0 0 0 0 8 -4 11 -3 -1 7'
sH='12 0.155 0.17 0.358 0.375 0.594 0.61 0.642 0.657 0.845 0.861 0.94 0.955 9 2.0 22.0 23.0 30.0 32.0 34.0 43.0 59.5 75.0 4 4.55 6.57 6.69 7.33 9 -0.000292 -8.47e-06 0.0 0.000147 0.000498 0.00451 0.0123 0.0215 0.0239 4 -0.552 -0.314 -0.0117 -0.00422 7 -0.0119 -0.00313 -0.000216 0.000161 0.00311 0.0263 0.0273 5 -0.443 -0.257 -0.189 -0.16 -0.145 4 -2.77 -2.52 -1.92 -0.721 9 -0.561 -0.529 -0.502 -0.143 -0.0972 0.00673 0.11 1.31 1.83 6 -0.658 0.454 1.19 1.58 1.73 1.92 3 -0.27 -0.18 0.136 4 0.516 0.924 0.94 0.986 5 0.0503 0.0958 0.0996 0.121 0.142 6 -0.0961 -0.0132 -0.00521 0.0936 0.124 0.192 4 -0.987 -0.742 -0.298 0.643 4 0.0395 0.205 0.68 0.959 6 0.156 0.163 0.166 0.173 0.176 0.185 4 -0.134 -0.13 -0.088 -0.000835 2 0.122 1.58 4 0.0327 0.0452 0.0462 0.0763 3 0.0286 0.0305 0.0785 2 11.4 11.5 4 0.719 0.821 1.18 2.04 6 7.2 7.92 7.99 8.91 9.1 9.83 6 0.375 0.484 0.845 0.908 0.924 0.955 2 -0.00821 0.0 1 -0.00551 2 5.59 6.47 4 -0.116 -0.0655 -0.0448 0.23 2 4.12 6.43 1 6.55 0 0 0 0'
sA='1.16 -0.000998 1.83 11.7 0.0732 39.8 0.867 0.226 -0.182 1.18 -1.78 -1.54 34.3 2.78 2.48 -0.604 -1.95 -18.7 -0.969 -34.6 28.6 -4.09 0.194 -0.393 0.59 3.4 -0.829 1.09 0.103 -1.12 0.4 0.395 -0.263 1.12 0.4'
sP='-2.34 7.0 0.842 3.33 -0.827 6.0 1.67 5.67 0.102 19.3 2.89 11.3 2.7 41.3 11.0 26.7'
sQ='-2.34 7.0 0.85 3.67 -0.827 6.0 1.59 6.0 0.102 19.3 2.65 10.0 2.7 41.3 11.1 27.0'
F=list(map(int,sF.split()));T=list(map(int,sT.split()));V=list(map(int,sV.split()))
_h=sH.split();TH=[];_i=0
for _ in range(35):
 c=int(_h[_i]);_i+=1;TH.append([float(x) for x in _h[_i:_i+c]]);_i+=c
A=list(map(float,sA.split()));CP=list(map(float,sP.split()));CF=list(map(float,sQ.split()))
INIT=-3.502284;A0=27.3
W=[1/math.log2(i+2) for i in range(10)];WS=[0.]
for w in W: WS.append(WS[-1]+w)
SC=[1,.1,.35,.12];PR=[2/17,6/17,3/17,6/17];MU=[0.,3.,6.,14.]
def PO(q,sl,pm,CE):
 wf=[pm*100,sum(s>.10 for s in sl),sum(q),sum(x>.05 for x in q)]
 ds=[sum(((wf[i]-CE[t*4+i])*SC[i])**2 for i in range(4)) for t in range(4)]
 m=min(ds);w=[PR[t]*E(-(ds[t]-m)) for t in range(4)];s=sum(w)
 return [x/s for x in w]
def GT(p,a): return .001 if a>=60 else (min(p,.05) if a>45 else p)
def PB(ot):
 d=[0.]*13;d[0]=1.
 for x in ot:
  nd=[0.]*13
  for k in range(13):
   nd[k]+=d[k]*(1-x);nd[min(k+1,12)]+=d[k]*x
  d=nd
 return d
def VL(Ln,pk,ot,al):
 if Ln==0:
  r=1.
  for x in al: r*=1-x
  return 5*r
 d=PB(ot);p2=p4=p6=0.
 for mk in range(1<<Ln):
  pr=1.;g=0.;h=0
  for i in range(Ln):
   if mk>>i&1: pr*=pk[i];g+=W[i];h+=1
   else: pr*=1-pk[i]
  for to in range(13):
   pt=d[to]
   if not pt: continue
   tt=h+to;s=0. if tt==0 else g/WS[max(Ln,min(tt,10))];q=pr*pt
   if s>=.2: p2+=q
   if s>=.4: p4+=q
   if s>=.6: p6+=q
 return 2*(p2+p4+p6)
def PG(x):
 fv=INIT
 for t in range(90):
  b=t*15;i=0
  while F[b+i]>0:
   f=F[b+i]-1;i=2*i+1 if x[f]<=TH[f][T[b+i]] else 2*i+2
  fv+=.01*V[b+i]
 return SG(fv)
def RZ(vs):
 s=sorted(vs);n=len(vs);m=sum(vs)/n;sd=PS(vs) if n>1 else 1.
 if not sd: sd=1.
 return ([BL(s,v)/max(1,n-1) for v in vs],[(v-m)/sd for v in vs])
def rank(gs):
 seen=set();el=[];es=[]
 for g in gs:
  if not isinstance(g,dict): continue
  gid=g.get('id');vi=NM(g.get('visits'))
  if not isinstance(gid,str) or vi is None or gid in seen: continue
  seen.add(gid);dv=g.get('daily_visits');d=[v if (v:=NM(x)) is not None and v>0 else 0. for x in dv] if isinstance(dv,list) else []
  r=(gid,vi,N0(g.get('favorites')),N0(g.get('avg_session_min')),N0(g.get('days_since_release')),d)
  (el if vi<25000 else es).append(r)
 pm=0.
 if es and min(len(r[5]) for r in es)>0:
  pm=MD([SP([(i,L(v)) for i,v in enumerate(r[5])])[0] for r in es if all(v>0 for v in r[5])])
 if not el: return []
 B=[]
 for gid,vi,fav,se,ag,d in el:
  n=len(d);need=100000-vi;fsh=(fav+2)/(vi+60) if vi+60 else 0.
  pts=[(i,L(d[i])) for i in range(n) if d[i]>0];sf,itr,r2,_,_=FT(pts)
  lreg=E(C(itr+sf*(n-1),-50,50)) if pts else 0.
  p12=[p for p in pts if p[0]<n-2];s12r,i12,r212,rs12,se12=FT(p12);np12=len(p12)
  s12=C(s12r,-.12,.28)*(np12/(np12+2)) if np12>=2 else 0.
  l12=E(C(i12+C(s12r,-.12,.28)*(n-1),-50,50)) if p12 else lreg
  sm=[sum(vs)/len(vs) if (vs:=[d[j] for j in range(max(0,i-1),min(n,i+2)) if d[j]>0]) else 0. for i in range(n)]
  psm=[(i,L(sm[i])) for i in range(n) if sm[i]>0];ssmr,ism,_,_,_=FT(psm);ssm=C(ssmr,-.12,.28)
  lsm=E(C(ism+ssm*(n-1),-50,50)) if psm else lreg
  l3=d[-3:];lv3=sum(l3)/len(l3) if l3 else 0.;mp=MD([v for v in d[:-2] if v>0])
  spk=max(d[-2:])/max(1,mp) if mp>0 and d else 0.;cap=3*mp if mp>0 else float('inf')
  lsu=sum(min(v,cap) for v in l3)/len(l3) if l3 else 0.;lu=max(1.,min(lsm,max(lsu,l12*1.5)))
  sh=1/(1+(se12/.05)**2) if np12>=3 else .25;ssh=C(s12*sh+ssm*(1-sh)*.5,-.12,.28)
  m14=L((PF(lu,ssh,pm,14)+30)/(need+30));lo=-.05;hi=.6
  for _ in range(40):
   md=(lo+hi)/2
   if PF(lu,md,pm,30)<need: lo=md
   else: hi=md
  rq=(lo+hi)/2;df=[L(d[i]/d[i-1]) for i in range(1,n) if d[i]>0 and d[i-1]>0];vol=PS(df) if len(df)>2 else 0.
  nz=[(i,v) for i,v in enumerate(d) if v>0];npos=len(nz)
  lm=L(sum(v for _,v in nz)/npos+1) if nz else 0.;ll=L(nz[-1][1]+1) if nz else 0.
  e7=[v for v in d[:7] if v>0];ea=sum(e7)/len(e7) if e7 else 0.;l7=[v for v in d[7:] if v>0] if n>7 else []
  la=sum(l7)/len(l7) if l7 else lv3;gr=L((la+1)/(ea+1)) if ea>0 else 0.
  qu=.9*LG(fsh)+.8*LG(se+.5);fshr=fav/max(1,vi);lq=.9*LG(fshr+.002)+.8*LG(se+.5)
  fr=LG(fav/max(1.,sum(d[-7:]))+.002);lre=C(L(d[-1])-(itr+sf*(n-1)),-1.5,1.5) if pts and d and d[-1]>0 else 0.
  sl3=C(SP([p for p in pts if p[0]>=n-3])[0],-.4,.4);dd=L((d[-1]+1)/(max(d)+1)) if d else 0.
  gd=C(13+2.2*qu-14*vol+7*r212,4,30);mdyn=L((PF(lu,ssh,pm,round(gd))+30)/(need+30));llu=L(lu+1);smr=ssh-rq
  B.append((gid,ag,npos,ssh,lq,mdyn,m14,[0,ag,ll,pm*ssh*10,r212*m14,pm,dd,fr,0,0,lre,0,rq,ssm,mdyn,r2,rs12,smr,gr,fsh,fshr,L(need),math.log1p(spk),LG(vi+1),0,ssh*llu,smr*llu,L(lsu+1),sl3,L(lv3+1),lm,np12,npos,1.*(ag<=4),lm]))
 r_lq,_=RZ([b[4] for b in B]);_,z_ss=RZ([b[3] for b in B]);r_md,z_md=RZ([b[5] for b in B]);r_m14,_=RZ([b[6] for b in B])
 pg=[];pr=[]
 for k,b in enumerate(B):
  x=b[7];x[0]=r_lq[k];x[8]=z_ss[k];x[9]=z_md[k];x[11]=r_md[k];x[24]=r_m14[k]
  pg.append(PG(x));pr.append(SG(A0+sum(A[i]*x[i] for i in range(35))))
 p0=[GT(C(.35*pg[k]+.65*pr[k],.001,.999),B[k][1]) for k in range(len(B))]
 po0=PO(p0,[b[3] for b in B],pm,CP);p=[]
 for k,b in enumerate(B):
  wg=.35+(.25 if b[2]==1 else (-.30 if 2<=b[2]<=7 else 0.))+.10*po0[3]-.10*po0[1];wg=C(wg,.02,.85)
  p.append(GT(C(wg*pg[k]+(1-wg)*pr[k],.001,.999),b[1]))
 po=PO(p,[b[3] for b in B],pm,CF);od=sorted(range(len(B)),key=lambda i:(-p[i],B[i][0]))
 top=od[:10];rest=od[10:];sp=sum(p);VM=[]
 for Ln in range(min(10,len(top))+1):
  tot=0.
  for t in range(4):
   if MU[t]==0: sc=[0.]*len(p)
   else:
    c=MU[t]/sp if sp else 0.;sc=[min(x*c,.999) for x in p]
   tot+=po[t]*VL(Ln,[sc[i] for i in top],[sc[i] for i in rest],sc)
  VM.append(tot)
 vx=max(VM)
 if VM[0]>=vx-1e-9: Lc=0
 else:
  ent=(-sum(x*L(x) for x in po if x>0))/L(4);eps=.24+4*ent*ent
  Lc=max(i for i in range(len(VM)) if VM[i]>=vx-eps)
 return [B[top[i]][0] for i in range(Lc)]
def main():
 idir=sys.argv[1] if len(sys.argv)>1 else (os.environ.get('MAKEFUN_INPUT_DIR') or '/input')
 odir=sys.argv[2] if len(sys.argv)>2 else (os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output')
 os.makedirs(odir,exist_ok=True)
 try: fs=sorted(f for f in os.listdir(idir) if f.endswith('.in'))
 except Exception: fs=[]
 for fn in fs:
  r=[]
  try:
   with open(os.path.join(idir,fn)) as fh: data=json.load(fh)
   gs=data.get('games') if isinstance(data,dict) else None
   if isinstance(gs,list): r=rank(gs)
  except Exception: r=[]
  with open(os.path.join(odir,fn[:-3]+'.out'),'w') as fh: fh.write(json.dumps({'ranked':r}))
main()
