import pickle, itertools, numpy as np, pandas as pd, prop
S4=pickle.load(open('mix_pq4h.pkl','rb')); S1=pickle.load(open('mix_pq1d.pkl','rb'))
def get(store,key,barh):
    T=store[key].copy(); T['barh']=barh; return T[pd.to_datetime(T.t_in)>=pd.Timestamp('2023-11-15')]
C={
 'C1_4h_donch55_long_trail5': get(S4,"donch|{'N': 55, 'filt': 'ema200', 'side': 'long', 'slm': 2}|trail5",4),
 'C2_4h_donch55_both_trail5': get(S4,"donch|{'N': 55, 'filt': 'ema200', 'side': 'both', 'slm': 2}|trail5",4),
 'C3_1d_donch55_both_trail5': get(S1,"donch|{'N': 55, 'filt': 'none', 'side': 'both', 'slm': 2}|trail5",24),
 'C4_1d_ema20x100_both_trail5': get(S1,"emax|{'f': 20, 's': 100, 'side': 'both', 'slm': 3}|trail5",24),
}
C['M1_C1+C3']=pd.concat([C['C1_4h_donch55_long_trail5'],C['C3_1d_donch55_both_trail5']])
C['M2_C2+C3+C4']=pd.concat([C['C2_4h_donch55_both_trail5'],C['C3_1d_donch55_both_trail5'],C['C4_1d_ema20x100_both_trail5']])
P={k:prop.paths(v) for k,v in C.items()}
pickle.dump(P,open('paths.pkl','wb'))
rows=[]
for k,p in P.items():
    for r,mp in itertools.product((0.0025,0.005,0.0075,0.01),(2,3,4,6)):
        tr=prop.campaign(p,'2024-01-15','2025-01-15',r,mp); te=prop.campaign(p,'2025-07-01','2026-07-08',r,mp)
        rows.append(dict(strat=k,r=r*100,maxpos=mp,ok_tr=tr['ok'],ko_tr=tr['ko'],ok_te=te['ok'],ko_te=te['ko'],j_te=te['days_ok']))
R=pd.DataFrame(rows); R['score_tr']=R.ok_tr-R.ko_tr
R.to_csv('prop_grid.csv',index=False)
best=R.loc[R.groupby('strat').score_tr.idxmax()]
pd.set_option('display.width',200)
print(best.round(1).to_string(index=False))
