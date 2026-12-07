import glob, numpy as np, pandas as pd
def bt(d, mode):
    c=d.c.values; o=d.o.values
    e50=pd.Series(c).ewm(span=50,adjust=False).mean().values
    e200=pd.Series(c).ewm(span=200,adjust=False).mean().values
    sig=np.where(e50>e200,1,-1); sig[:200]=0
    trades=[]; pos=0; ent=0
    for i in range(200,len(c)-1):
        want=sig[i]
        if mode=='long' and want==-1: want=0
        if want!=pos:
            px=o[i+1]
            if pos!=0: trades.append(pos*(px/ent-1))
            pos=want; ent=px
    if pos!=0: trades.append(pos*(c[-1]/ent-1))
    return np.array(trades)
def stats(tf,mode):
    rows=[]; allt=[]
    for f in sorted(glob.glob(f'{tf}/*.parquet')):
        d=pd.read_parquet(f).reset_index(drop=True)
        if len(d)<400: continue
        t=bt(d,mode); allt+=list(t)
        eq=np.cumprod(1+t) if len(t) else np.array([1.0])
        dd=(1-eq/np.maximum.accumulate(eq)).max() if len(t) else 0
        bh=d.c.iloc[-1]/d.c.iloc[200]-1
        rows.append((f.split('/')[-1][:-8],len(t),eq[-1]-1,dd,bh))
    a=np.array(allt); w=a[a>0]; l=a[a<=0]
    R=pd.DataFrame(rows,columns=['sym','n','ret','dd','bh'])
    return dict(tf=tf,mode=mode,trades=len(a),wr=100*len(w)/len(a),pf=w.sum()/-l.sum(),
        avg=100*a.mean(),ret_med=100*R.ret.median(),ret_mean=100*R.ret.mean(),win_coins=(R.ret>0).sum(),
        coins=len(R),dd=100*R.dd.mean(),bh=100*R.bh.median(),btc=100*R.set_index('sym').ret.get('BTCUSDT',np.nan)), R
out=[]
for tf in ['pq5','pq','pq1h','pq4h','pq1d']:
    for mode in ['ls','long']:
        s,R=stats(tf,mode); out.append(s)
pd.set_option('display.width',200)
print(pd.DataFrame(out).round(1).to_string())
