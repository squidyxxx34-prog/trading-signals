"""Backtest supports/résistances (crypto perps). Niveau S/R = >=2 pivots (k=5) à moins de 0,3 ATR.
3 stratégies : REBOND (limite sur le niveau), CASSURE (clôture au-delà -> entrée ouverture suivante),
RETEST (après cassure, limite au retour sur le niveau). SL = niveau -/+ 0,5 ATR, TP = 2R. Filtre tendance EMA200 en option."""
import glob, sys, numpy as np, pandas as pd
RNG=np.random.default_rng(0)
K, TOL, SLA, RR, EXP = 5, 0.3, 0.5, 2.0, 500
def atr(h,l,c,n=14):
    pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))
    return pd.Series(tr).ewm(alpha=1/n,adjust=False).mean().values
def outcome(h,l,f,side,e,sl,tp,limit):
    hs=(l[f:f+EXP]<=sl) if side==1 else (h[f:f+EXP]>=sl)
    ht=(h[f:f+EXP]>=tp) if side==1 else (l[f:f+EXP]<=tp)
    if limit: ht[0]=False
    iS=hs.argmax() if hs.any() else 10**9; iT=ht.argmax() if ht.any() else 10**9
    if iS==iT==10**9: return None
    return -1.0 if iS<=iT else RR
def bt(d):
    o,h,l,c=(d[x].values.astype(float) for x in 'ohlc'); n=len(c); a=atr(h,l,c)
    ema=pd.Series(c).ewm(span=200,adjust=False).mean().values
    lv=[]  # [prix, touches, cassé(0/1), sens cassure, idx cassure, retesté]
    out=[]
    for i in range(210,n-1):
        for L in lv:
            lvl=L[0]
            if L[1]<2: continue
            if not L[2]:
                # cassure
                for side in (1,-1):
                    if (side==1 and c[i]>lvl+0.0 and c[i-1]<=lvl) or (side==-1 and c[i]<lvl and c[i-1]>=lvl):
                        e=o[i+1]; sl=lvl-side*SLA*a[i]; r=abs(e-sl)
                        if side*(e-sl)>0 and r/e>0.001:
                            res=outcome(h,l,i+1,side,e,sl,e+side*RR*r,False)
                            if res is not None: out.append(('CASSURE',side,res,2*0.0005*e/r,side*(c[i]-ema[i])>0))
                        L[2],L[3],L[4]=1,side,i
                if L[2]: continue
                # rebond : support si clôture préc. au-dessus, touché par la mèche
                for side in (1,-1):
                    if (side==1 and c[i-1]>lvl and l[i]<=lvl-0.05*a[i]) or (side==-1 and c[i-1]<lvl and h[i]>=lvl+0.05*a[i]):
                        e=lvl; sl=lvl-side*SLA*a[i]; r=abs(e-sl)
                        if r/e>0.001:
                            res=outcome(h,l,i,side,e,sl,e+side*RR*r,True)
                            if res is not None: out.append(('REBOND',side,res,2*0.0005*e/r,side*(c[i-1]-ema[i-1])>0))
            elif not L[5] and i-L[4]<=50 and i>L[4]+1:
                side=L[3]
                if (side==1 and l[i]<=lvl) or (side==-1 and h[i]>=lvl):
                    e=lvl; sl=lvl-side*SLA*a[i]; r=abs(e-sl); L[5]=1
                    if r/e>0.001:
                        res=outcome(h,l,i,side,e,sl,e+side*RR*r,True)
                        if res is not None: out.append(('RETEST',side,res,2*0.0005*e/r,side*(c[i-1]-ema[i-1])>0))
        lv=[L for L in lv if not (L[2] and (L[5] or i-L[4]>50))]
        p=i-K  # pivot confirmé
        for price,is_hi in ((h[p],h[p]==h[p-K:p+K+1].max()),(l[p],l[p]==l[p-K:p+K+1].min())):
            if not is_hi: continue
            for L in lv:
                if not L[2] and abs(L[0]-price)<=TOL*a[i]:
                    L[0]=(L[0]*L[1]+price)/(L[1]+1); L[1]+=1; break
            else: lv.append([price+RNG.uniform(-1.5,1.5)*a[i],1,0,0,0,0])
        lv=lv[-60:]
    return out
rows=[]
for tf in sys.argv[1:]:
    for f in sorted(glob.glob(f'{tf}/*.parquet')):
        for s,side,res,fee,trend in bt(pd.read_parquet(f).reset_index(drop=True)):
            rows.append((tf,s,res,fee,trend))
T=pd.DataFrame(rows,columns=['tf','strat','r','fee','trend']); T.to_csv('sr_res.csv',index=False)
