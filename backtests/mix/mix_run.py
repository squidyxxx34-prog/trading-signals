import pickle, pandas as pd, mix
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',90)
for folder,barh,split in [('pq4h',4,'2025-07-01'),('pq1d',24,'2025-01-01')]:
    R,store,data=mix.research(folder,barh,split)
    R.to_csv(f'mix_{folder}.csv',index=False); pickle.dump(store,open(f'mix_{folder}.pkl','wb'))
    rob=R[(R.r_tr>0.05)&(R.r_te>0.05)&(R.coins_pos>=8)&(R.n_te>=40)].sort_values('r_te',ascending=False)
    print(f'===== {folder}: {len(R)} configs, robustes {len(rob)}')
    print(rob.head(25)[['key','n','n_te','wr','r_tr','r_te','r_gross','coins_pos']].round(3).to_string(index=False))
    print('meilleures par famille (r_tr):')
    print(R.sort_values('r_tr',ascending=False).groupby('fam').head(2)[['key','n','r_tr','r_te','coins_pos']].round(3).to_string(index=False))
