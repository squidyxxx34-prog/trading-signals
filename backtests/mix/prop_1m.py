import pickle, itertools, pandas as pd, numpy as np, prop
S4=pickle.load(open('mix_pq4h.pkl','rb')); S1=pickle.load(open('mix_pq1d.pkl','rb'))
def get(store,key,barh):
    T=store[key].copy(); T['barh']=barh; return T[pd.to_datetime(T.t_in)>=pd.Timestamp('2023-11-15')]
L={
 'C1':get(S4,"donch|{'N': 55, 'filt': 'ema200', 'side': 'long', 'slm': 2}|trail5",4),
 'C2s':None,
 'C3':get(S1,"donch|{'N': 55, 'filt': 'none', 'side': 'both', 'slm': 2}|trail5",24),
 'C5':get(S4,"donch|{'N': 20, 'filt': 'ema200', 'side': 'long', 'slm': 2}|trail5",4),
 'C6':get(S4,"emax|{'f': 50, 's': 200, 'side': 'long', 'slm': 3}|trail5",4),
 'C4':get(S1,"emax|{'f': 20, 's': 100, 'side': 'both', 'slm': 3}|trail5",24),
 'C8':get(S4,"donch|{'N': 20, 'filt': 'ema200', 'side': 'both', 'slm': 2}|trail3",4),
}
c2=get(S4,"donch|{'N': 55, 'filt': 'ema200', 'side': 'both', 'slm': 2}|trail5",4); L['C2s']=c2[c2.side==-1]
MIX={'M1':['C1','C3'],'M1+C2s':['C1','C3','C2s'],'M1+C5':['C1','C3','C5'],'M_all':['C1','C2s','C3','C4','C5','C6'],'M_fast':['C5','C8','C3'],'C8':['C8'],'C5+C2s':['C5','C2s']}
P={k:prop.paths(pd.concat([L[x] for x in v])) for k,v in MIX.items()}
pickle.dump(P,open('paths_1m.pkl','wb'))
rows=[]
for k,p in P.items():
    for r,mp,sc in itertools.product((0.0075,0.01,0.015,0.02,0.03),(2,3,4,6),('flat','combo')):
        tr=prop.campaign(p,'2024-01-15','2025-05-15',r,mp,days=30,step_days=2,scale=sc)
        te=prop.campaign(p,'2025-07-01','2026-11-05',r,mp,days=30,step_days=2,scale=sc)
        rows.append(dict(mix=k,r=r*100,mp=mp,sc=sc,ok_tr=tr['ok'],ko_tr=tr['ko'],ok_te=te['ok'],ko_te=te['ko'],j_te=te['days_ok']))
R=pd.DataFrame(rows); R.to_csv('prop_1m.csv',index=False)
pd.set_option('display.width',200)
print(R.sort_values('ok_tr',ascending=False).head(15).round(1).to_string(index=False))
print(R.loc[R.groupby('mix').ok_tr.idxmax()].round(1).to_string(index=False))
