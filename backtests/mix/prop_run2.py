import pickle, itertools, pandas as pd, prop
P=pickle.load(open('paths.pkl','rb'))
rows=[]
for k in ['M1_C1+C3','C1_4h_donch55_long_trail5','C3_1d_donch55_both_trail5']:
    for r,mp,sc in itertools.product((0.0025,0.004,0.005),(3,4,6),('flat','anti','buffer','combo')):
        tr=prop.campaign(P[k],'2024-01-15','2025-01-15',r,mp,scale=sc,until='2025-06-30')
        te=prop.campaign(P[k],'2025-07-01','2026-06-01',r,mp,scale=sc,until='2026-12-06')
        rows.append(dict(strat=k,r=r*100,mp=mp,scale=sc,ok_tr=tr['ok'],ko_tr=tr['ko'],ok_te=te['ok'],ko_te=te['ko'],j_tr=tr['days_ok'],j_te=te['days_ok']))
        print(rows[-1],flush=True)
R=pd.DataFrame(rows); R.to_csv('prop_grid2.csv',index=False)
