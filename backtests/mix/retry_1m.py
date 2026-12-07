import pickle, numpy as np, pandas as pd, prop
P=pickle.load(open('paths_1m.pkl','rb'))
def chain(p,t0,t1,r,mp,sc,days=30):
    i0=prop.GRID.searchsorted(pd.Timestamp(t0,tz='UTC')); i1=prop.GRID.searchsorted(pd.Timestamp(t1,tz='UTC'))
    out=[]
    for s in range(i0,i1,12):
        end=s+days*6; cur=s; buys=0; ok=False
        while cur<end-6:
            buys+=1; st,d=prop.sim(p,cur,end-cur,r,mp,scale=sc)
            if st==1: ok=True; break
            if st==0: break
            cur+=max(int(d*6),6)
        out.append((ok,buys))
    a=np.array(out); return a[:,0].mean()*100, a[:,1].mean(), np.percentile(a[:,1],90)
for mix,r,mp,sc in [('M1+C2s',0.01,2,'combo'),('M1+C2s',0.0075,3,'flat'),('M1',0.01,2,'flat'),('M1+C5',0.01,2,'combo'),('M1+C2s',0.015,2,'combo')]:
    tr=chain(P[mix],'2024-01-15','2025-05-15',r,mp,sc); te=chain(P[mix],'2025-07-01','2026-11-05',r,mp,sc)
    print(mix,r*100,mp,sc,'| 2024-25: %.0f%% validé en 30 j, %.1f challenges (p90 %d)'%tr,'| 2025-26: %.0f%%, %.1f (p90 %d)'%te)
