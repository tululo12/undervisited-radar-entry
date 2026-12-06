import sys,os,json,math
from bisect import bisect_left as bl
E=math.exp;L=math.log;Q=math.sqrt
S=[int(x)for x in"1 60 0 36 0 0 2 278 0 0 92 0 0 1 60 0 91 0 0 2 244 0 0 92 0 0 1 60 0 91 0 0 92 309 0 0 213 0 0 1 60 0 136 0 0 2 278 0 0 0 12 0 25 45 0 0 0 12 0 25 46 0 0 0 12 0 34 180 0 0 245 0 0 12 0 46 169 0 0 35 0 0 12 0 46 169 0 0 35 0 0 12 0 68 125 0 0 11 0 0 12 0 111 4 0 0 200 0 0 12 0 111 100 0 0 25 0 0 12 0 111 100 0 0 67 0 0 12 0 111 100 0 0 200 0 0 15 12 0 68 0 0 7 158 0 0 25 0 0 15 68 0 122 0 0 7 158 0 0 67 0 0 16 235 103 0 0 170 0 0 7 37 0 0 67 0 0 16 235 122 0 0 170 0 0 7 37 0 0 67 0 0 16 235 122 0 0 299 0 0 145 126 0 0 69 0 0 25 46 169 0 0 35 0 0 0 25 49 0 122 0 0 0 25 50 92 0 0 24 0 0 0 25 50 92 0 0 24 0 0 0 25 50 92 0 0 24 0 0 0 25 50 92 0 0 156 0 0 0 25 50 92 0 0 156 0 0 0 25 50 277 0 0 156 0 0 0 25 177 243 0 0 211 0 0 0 25 233 167 0 0 10 0 0 0 34 191 0 151 0 0 224 133 0 0 190 0 0 34 331 0 151 0 0 276 0 177 0 0 67 0 149 148 0 0 288 0 0 67 0 199 38 0 0 245 0 0 67 0 200 0 0 67 0 320 5 0 0 200 0 0 68 102 234 0 0 0 11 10 0 0 36 0 0 68 102 234 0 0 0 25 122 0 0 0 78 0 134 145 0 0 0 78 0 134 145 0 0 223 0 0 79 51 0 52 0 0 135 8 0 0 179 0 0 79 51 0 52 0 0 135 8 0 0 179 0 0 79 51 0 52 0 0 135 47 0 0 179 0 0 92 13 0 34 0 0 213 57 0 0 81 0 0 92 68 102 0 0 122 0 0 213 57 0 0 81 0 0 92 149 34 0 0 116 0 0 213 57 0 0 3 0 0 92 149 34 0 0 116 0 0 213 57 0 0 225 0 0 103 79 0 14 0 0 115 221 0 0 68 0 0 104 79 0 46 0 0 56 26 0 0 0 111 138 310 0 0 0 67 0 25 0 0 111 138 310 0 0 0 112 83 0 0 35 0 0 111 138 310 0 0 0 112 83 0 0 35 0 0 137 266 23 0 0 222 0 0 138 61 0 0 37 0 0 137 266 23 0 0 222 0 0 138 61 0 0 101 0 0 144 127 0 0 147 90 0 0 0 155 127 298 0 0 0 25 50 0 0 0 155 127 298 0 0 0 89 0 92 0 0 155 127 298 0 0 0 89 0 212 0 0 166 11 0 0 168 114 0 0 266 0 0 189 56 146 0 0 0 34 191 0 0 89 0 0 189 56 188 0 0 0 79 0 12 0 0 189 56 188 0 0 0 79 0 12 0 0 189 56 267 0 0 0 34 191 0 0 89 0 0 189 56 267 0 0 0 79 0 7 0 0 199 287 9 0 0 178 0 0 279 321 0 0 123 0 0 210 0 177 155 0 0 211 0 0 210 0 232 155 0 0 222 0 0 243 0 232 155 0 0 23 0 0 245 34 180 0 0 0 59 0 0 245 199 287 0 0 35 0 0 59 0 0 245 199 287 0 0 35 0 0 59 0 0 254 69 56 0 0 122 0 0 79 0 7 0 0 255 16 103 0 0 69 0 0 80 0 6 0 0 255 103 14 0 0 69 0 0 82 48 0 0 15 0 0 255 103 34 0 0 69 0 0 113 100 0 0 15 0 0 255 103 79 0 0 16 0 0 82 48 0 0 6 0 0 256 103 168 0 0 16 0 0 6 150 0 0 80 0 0 257 103 169 0 0 115 0 0 124 0 289 0 0 276 0 232 265 0 0 222 0 0 279 199 58 0 0 321 0 0 123 157 0 0 117 0 0 300 168 114 0 0 266 0 0 11 0 0".split()]
V=[int(x)for x in"-1 0 1 0 2 0 1 -1 0 1 0 2 0 1 -1 0 1 0 -1 -1 1 -1 0 1 -1 2 0 -1 0 1 -1 -1 0 1 -1 -1 -1 0 1 -1 -1 0 -1 -1 1 -1 0 -1 -1 1 -1 -1 1 0 2 -1 -1 1 0 -1 -1 0 -1 1 -1 -1 0 -1 -1 1 -1 0 -1 0 -1 -2 -1 1 -1 1 2 -1 -2 1 -1 -1 1 -1 1 0 -2 3 -1 -1 2 -1 3 -1 -2 2 -1 -1 1 -1 3 -1 -2 -1 2 -1 0 0 2 0 -1 -1 1 -1 0 2 0 -1 0 1 0 2 -1 0 1 0 3 -1 0 1 0 3 -1 0 1 0 3 -1 0 1 0 3 -1 -1 0 0 2 -1 -1 2 -1 0 -1 -1 2 0 -1 -1 -1 1 -1 1 -1 -1 1 -1 1 -1 -1 2 0 -1 0 1 -2 0 -1 0 -1 1 -1 -1 0 -1 -1 -1 1 0 -1 2 -1 -1 0 -1 2 -1 2 -1 -1 2 0 -1 -1 -1 2 0 -1 -1 2 -1 0 -1 1 0 0 1 -1 0 -1 1 0 0 1 -1 0 -1 1 0 0 1 -1 0 -1 -1 0 0 -1 -1 2 0 -2 1 -1 0 -1 -1 2 -1 0 -2 0 0 -1 0 2 -1 0 -1 0 0 -1 1 0 -1 -1 2 1 -2 -1 2 -1 0 1 1 -1 -2 -1 0 1 -1 0 -1 -1 0 1 2 -1 -1 0 -1 0 1 3 -1 -1 0 1 -1 -1 1 -2 0 -1 1 1 -1 -1 1 -2 0 1 -1 -1 1 2 -1 0 0 -2 1 0 4 -1 0 -1 1 2 0 1 0 -1 1 2 -1 0 -1 0 -1 2 -1 0 1 0 -2 -2 1 4 1 0 1 -2 -1 -1 1 0 1 -2 -1 -1 1 1 0 -2 -1 1 3 0 1 0 -2 -1 0 2 -1 2 -1 0 1 0 -1 1 -1 -1 2 -1 0 -1 0 2 -1 0 -1 0 2 1 0 -1 0 0 0 -2 0 -1 -1 1 0 -2 0 -1 -1 1 0 -1 0 -2 1 -1 -1 0 2 0 -2 -1 3 -1 0 3 -1 1 -2 -1 -1 1 0 4 -1 2 -2 -1 2 -1 1 7 -1 2 -2 0 -1 1 0 5 5 0 -2 -1 -1 1 -1 10 6 0 -2 -1 -1 2 24 -1 -1 3 -1 0 1 -1 1 -1 0 -2 0 1 -1 1 -1 0 -1 0".split()]
TH=[[float(y)for y in t.split()]for t in"0.144 0.186 0.228 0.312 0.333 0.353 0.605 0.625 0.688 0.856 0.94|-0.591 -0.521 -0.314 -0.0531 -0.00591|2.0 30.0 59.5 68.0|-0.000257 0.0 0.00358 0.0106 0.0123|-2.63 -2.55 -2.42 -2.14 -1.91 -0.681 -0.576 -0.468|-0.298 -0.168 -0.121 -0.012 0.132 0.161|-0.0119 0.000161 0.0263|-0.693 -0.452 -0.281 -0.182 -0.164 -0.145|-0.524 -0.143 -0.112 1.83|0.0465 0.0902 0.0958 0.1 0.144|0.0285 0.031 0.0447 0.0462 0.0747 0.0771 0.081|0.214 0.484 0.61 0.718 0.847 0.948|-0.0668 -0.0484 0.0527 0.213 0.278 0.347|-0.0137 -0.00556 -0.00085 0.0013 0.0979 0.124 0.176 0.198|-0.0068 0.0 0.00112 0.289|6.59 6.72 7.2 7.99 9.03|0.52 0.877 0.918 0.96|-0.206 -0.137 -0.131 0.00747|6.57 7.48|4.17 5.22 5.39 5.56|0.086 0.161 0.164 0.167 0.276|-0.129 0.494 1.19 1.4|4.18 6.2 7.13|-1.93 -0.944 -0.816 -0.212|0.629 0.725 0.794|4.27 4.68 6.04 6.86|0.709 0.918 0.94|11.3 11.4 11.5|0.114 1.58|0.0283 0.083|0.0468||||".split("|")]
A=[float(x)for x in"1.2 0.073 -0.001 12.0 0.23 -1.8 40.0 0.87 -0.18 34.0 -35.0 -0.6 0.1 2.8 3.4 -0.39 0.59 -19.0 1.8 1.1 -1.9 1.2 -1.1 2.5 0.19 0.4 -1.5 -4.1 -0.97 29.0 -0.83 0.39 -0.26 1.1 0.4".split()]
CP=[float(x)for x in"-2.34 7.0 0.838 3.33 -0.827 6.0 1.73 6.33 0.102 19.3 2.98 12.7 2.7 41.3 10.9 27.3".split()]
CF=[float(x)for x in"-2.34 7.0 0.846 3.67 -0.827 6.0 1.61 6.0 0.102 19.3 2.83 11.3 2.7 41.3 10.9 27.0".split()]
def num(x):
 try:
  v=float(x);return v if math.isfinite(v)else 0.
 except:return 0.
def clip(x,a,b):return a if x<a else b if x>b else x
def med(u):
 u=sorted(u);n=len(u);return 0 if not n else u[n//2]if n%2 else(u[n//2-1]+u[n//2])/2
def mn(w):return sum(w)/len(w)if w else 0
def psd(u):
 if not u:return 0.
 m=mn(u);return Q(sum((x-m)**2 for x in u)/len(u))
def sp(p):
 if len(p)<2:return 0,p[0][1]if p else 0
 n=len(p);x=sum(a for a,b in p)/n;y=sum(b for a,b in p)/n
 xx=sum((a-x)**2 for a,b in p);s=sum((a-x)*(b-y)for a,b in p)/xx if xx else 0
 return s,y-s*x
def fs(p):
 s,i=sp(p)
 if len(p)<3:return s,i,0,.5,.5
 n=len(p);x=sum(a for a,b in p)/n;y=sum(b for a,b in p)/n
 sr=sum((b-i-s*a)**2 for a,b in p);st=sum((b-y)**2 for a,b in p)
 xx=sum((a-x)**2 for a,b in p);rs=Q(sr/max(1,n-2))
 return s,i,1-sr/st if st else 0,rs,rs/Q(xx)if xx else .5
def pf(lv,sl,pm,g):
 c=lv;f=0.
 for t in range(30):c*=E((sl if t<g else 0)+pm);f+=c
 return f
def sg(z):return 1/(1+E(-clip(z,-30,30)))
def base(g,pm):
 vs,fv,ss,ag,d=g[1],g[2],g[3],g[4],g[5];n=len(d);nd=100000-vs
 fsh=(fv+2)/(vs+60);fshr=fv/max(1,vs);ls_=L(ss+.5)
 q=.9*L(fsh)+.8*ls_;lq=.9*L(fshr+.002)+.8*ls_;frc=L(fv/max(1,sum(d[-7:]))+.002)
 pts=[(i,L(v))for i,v in enumerate(d)if v>0]
 sf,ic,r2,rs,se=fs(pts);lrg=E(ic+sf*(n-1))if pts else 0
 p12=[p for p in pts if p[0]<n-2];s12r,i12,r212,rs12,se12=fs(p12);np12=len(p12)
 c12=clip(s12r,-.12,.28);s12=c12*np12/(np12+2)if np12>=2 else 0
 l12=E(i12+c12*(n-1))if p12 else lrg
 psm=[(i,L(v))for i,v in enumerate(mn([x for x in d[max(0,i-1):i+2]if x>0])for i in range(n))if v>0]
 fm=fs(psm);ssm=clip(fm[0],-.12,.28);lsm=E(fm[1]+ssm*(n-1))if psm else lrg
 l3=d[-3:];lv3=mn(l3);mp=med([v for v in d[:-2]if v>0])
 spk=max(d[-2:])/max(1,mp)if mp>0 and d else 0
 lsv=mn([min(v,3*mp if mp>0 else 1e18)for v in l3])
 lus=max(1.,min(lsm,max(lsv,l12*1.5)))
 shr=1/(1+(se12/.05)**2)if np12>=3 else .25
 ssh=clip(s12*shr+ssm*(1-shr)*.5,-.12,.28)
 m14=L((pf(lus,ssh,pm,14)+30)/(nd+30));lo=-.05;hi=.6
 for _ in range(40):
  md=(lo+hi)/2
  if pf(lus,md,pm,30)<nd:lo=md
  else:hi=md
 req=(lo+hi)/2
 dif=[L(d[i]/d[i-1])for i in range(1,n)if d[i]>0 and d[i-1]>0]
 vol=psd(dif)if len(dif)>2 else 0
 nz=[(i,v)for i,v in enumerate(d)if v>0];npos=len(nz)
 lm=L(mn([v for _,v in nz])+1)if nz else 0;ll=L(nz[-1][1]+1)if nz else 0
 er=mn([v for v in d[:7]if v>0]);lp=[v for v in d[7:]if v>0]
 gr=L(((mn(lp)if lp else lv3)+1)/(er+1))if er>0 else 0
 lrs=clip(L(d[-1])-(ic+sf*(n-1)),-1.5,1.5)if d and d[-1]>0 else 0
 sl3=clip(sp([p for p in pts if p[0]>=n-3])[0],-.4,.4)
 dd=L((d[-1]+1)/(max(d)+1))if d else 0
 mdyn=L((pf(lus,ssh,pm,round(clip(13+2.2*q-14*vol+7*r212,4,30)))+30)/(nd+30))
 return(lq,r212,m14,ag,ssh,frc,lrs,dd,req,fsh,r2,sl3,ssm,L(lus+1),vs,ssh-req,ll,lsv,rs12,mdyn,lv3,spk,lm,nd,gr,fshr,np12,npos,1. if ag<=4 else 0.)
def feats(bs,pm):
 ne=len(bs)
 def rk(k):
  vs=sorted(b[k]for b in bs);return lambda v:bl(vs,v)/max(1,ne-1)
 def zz(k):
  vs=[b[k]for b in bs];m=mn(vs);sd=psd(vs)if ne>1 else 1
  return lambda v:(v-m)/(sd or 1)
 r0,r2,r19,z4,z19=rk(0),rk(2),rk(19),zz(4),zz(19)
 return[[r0(b[0]),b[1]*b[2],b[3],pm*b[4]*10,b[5],b[6],pm,b[7],z4(b[4]),b[8],b[9],b[10],b[11],b[12],b[4]*b[13],L(b[14]+1),r2(b[2]),b[15],b[16],L(b[17]+1),b[18],z19(b[19]),L(b[20]+1),b[19],math.log1p(b[21]),b[22],r19(b[19]),L(b[23]),b[24],b[25],b[15]*b[13],float(b[26]),float(b[27]),b[28],b[22]]for b in bs]
def gbm(x):
 si=vi=0
 def tr():
  nonlocal si,vi
  s=S[si];si+=1
  if s==0:
   v=V[vi];vi+=1;return v
  a=tr();b=tr();q,r=divmod(s-1,11);return a if x[q]<=TH[q][r]else b
 return sg(-3.502284+.06*sum(tr()for _ in range(80)))
def gate(p,ag):return .001 if ag>=60 else min(p,.05)if ag>45 else p
SC=[1,.1,.35,.12];PR=[2/17,6/17,3/17,6/17]
def post(wf,C):
 w=[PR[t]*E(-sum(((wf[i]-C[4*t+i])*SC[i])**2 for i in range(4)))for t in range(4)]
 s=sum(w);return[x/s for x in w]
def score(bs,xs,pm):
 pgs=[gbm(x)for x in xs];prs=[sg(27.+sum(a*b for a,b in zip(A,x)))for x in xs]
 def wf(p):return[pm*100,sum(b[4]>.10 for b in bs),sum(p),sum(v>.05 for v in p)]
 po=post(wf([gate(clip(.35*pg+.65*pr,.001,.999),b[3])for pg,pr,b in zip(pgs,prs,bs)]),CP)
 p=[]
 for pg,pr,b in zip(pgs,prs,bs):
  wg=clip(.35+(.25 if b[27]==1 else-.30 if 2<=b[27]<=7 else 0)+.1*po[3]-.1*po[1],.02,.85)
  p.append(gate(clip(wg*pg+(1-wg)*pr,.001,.999),b[3]))
 return p,post(wf(p),CF)
W=[1/math.log2(i+2)for i in range(10)];WS=[sum(W[:k])for k in range(11)]
def ev(tp,op,Ln):
 if Ln==0:
  pr=1.
  for x in tp+op:pr*=1-x
  return 5*pr
 di=[1.]+[0.]*12
 for p in op:
  nd=[0.]*13
  for k in range(13):nd[k]+=di[k]*(1-p);nd[min(k+1,12)]+=di[k]*p
  di=nd
 sub=tp[:Ln];acc=0.
 for mask in range(1<<Ln):
  pr=1.;g=0.;h=0
  for i in range(Ln):
   if mask>>i&1:pr*=sub[i];g+=W[i];h+=1
   else:pr*=1-sub[i]
  if pr<1e-12:continue
  for to in range(13):
   if di[to]<1e-9:continue
   t2=h+to;s=0 if t2==0 else g/WS[max(Ln,min(t2,10))]
   acc+=pr*di[to]*((s>=.2)+(s>=.4)+(s>=.6))
 return 2*acc
def choose(ids,p,po2):
 od=sorted(range(len(p)),key=lambda i:(-p[i],ids[i]))
 sp_=[p[i]for i in od];top=sp_[:10];oth=sp_[10:];tot=sum(sp_)
 v=[0.]*(len(top)+1)
 for t,mu in enumerate((0,3,6,14)):
  if po2[t]<1e-9:continue
  if mu==0:tp=[0.]*len(top);op=[0.]*len(oth)
  else:
   c=mu/tot if tot else 1;tp=[min(.999,x*c)for x in top];op=[min(.999,x*c)for x in oth]
  for Ln in range(len(top)+1):v[Ln]+=po2[t]*ev(tp,op,Ln)
 mx=max(v)
 if v[0]>=mx-1e-9:return[]
 ee=.24+4*(sum(x*L(x)for x in po2 if x>0)/L(4))**2
 Ln=max(i for i in range(len(top)+1)if v[i]>=mx-ee)
 return[ids[od[i]]for i in range(Ln)]
def rank_games(games):
 el=[g for g in games if g[1]<25000]
 if not el:return[]
 pm=med([sp([(i,L(v))for i,v in enumerate(g[5])])[0]for g in games if g[1]>=25000 and g[5]and all(v>0 for v in g[5])])
 bs=[base(g,pm)for g in el];p,po2=score(bs,feats(bs,pm),pm)
 return choose([g[0]for g in el],p,po2)
def parse(data):
 gs=data.get("games")if isinstance(data,dict)else None
 if not isinstance(gs,list):return[]
 out=[];seen=set()
 for g in gs:
  if not isinstance(g,dict):continue
  gid=g.get("id");vis=g.get("visits")
  if not isinstance(gid,str)or isinstance(vis,bool)or not isinstance(vis,(int,float))or gid in seen:continue
  seen.add(gid);dv=g.get("daily_visits")
  out.append((gid,float(vis),num(g.get("favorites")),num(g.get("avg_session_min")),num(g.get("days_since_release")),[max(0,num(v))for v in dv]if isinstance(dv,list)else[]))
 return out
idir=sys.argv[1]if len(sys.argv)>1 else os.environ.get("MAKEFUN_INPUT_DIR","/input")
odir=sys.argv[2]if len(sys.argv)>2 else os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
os.makedirs(odir,exist_ok=True)
for name in sorted(os.listdir(idir)):
 if not name.endswith(".in"):continue
 try:
  with open(os.path.join(idir,name))as f:ranked=rank_games(parse(json.load(f)))
 except:ranked=[]
 with open(os.path.join(odir,name[:-3]+".out"),"w")as f:f.write(json.dumps({"ranked":ranked}))
