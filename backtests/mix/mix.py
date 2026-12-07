"""Recherche « mix » : familles de signaux x sorties x filtres, crypto perps, avec frais + funding.
Chaque trade a un SL (obligatoire Hyro) -> résultat en R. Une position max par crypto.
Entrée à l'ouverture de la bougie suivante, SL compté avant TP dans la même bougie."""
import glob, itertools, numpy as np, pandas as pd
from numba import njit

FEE = 0.0006          # 0,05 % taker + 0,01 % glissement, par côté
FUND8H = 0.0001       # funding moyen payé par les longs toutes les 8 h

def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().values
def rsi(c, n):
    d = np.diff(c, prepend=c[0]); up = pd.Series(np.maximum(d, 0)).ewm(alpha=1/n, adjust=False).mean()
    dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1/n, adjust=False).mean()
    return (100 - 100 / (1 + up / dn.replace(0, 1e-12))).values
def atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1/n, adjust=False).mean().values

def prep(d):
    o, h, l, c = (d[x].values.astype(float) for x in 'ohlc')
    I = dict(o=o, h=h, l=l, c=c, t=d.t.values, atr=atr(h, l, c))
    for n in (20, 50, 100, 200): I[f'e{n}'] = ema(c, n)
    for n in (20, 55): I[f'dh{n}'] = pd.Series(h).rolling(n).max().shift(1).values; I[f'dl{n}'] = pd.Series(l).rolling(n).min().shift(1).values
    I['rsi2'] = rsi(c, 2); I['sma5'] = pd.Series(c).rolling(5).mean().values
    m = pd.Series(c).rolling(20).mean(); s = pd.Series(c).rolling(20).std()
    I['bbu'], I['bbl'] = (m + 2*s).values, (m - 2*s).values
    w = (4*s/m); I['bbw_pct'] = w.rolling(120).rank(pct=True).values
    return I

# ---------- signaux (1 = long, -1 = short, 0 = rien), évalués à la clôture ----------
def signals(I, fam, p):
    c = I['c']; n = len(c); L = np.zeros(n, bool); S = np.zeros(n, bool)
    up = I['e50'] > I['e200']; dn = ~up
    if fam == 'donch':
        N = p['N']; L = c > I[f'dh{N}']; S = c < I[f'dl{N}']
    elif fam == 'pullback':
        th = p['th']; L = (I['rsi2'] < th) & (c > I['e200']) & up; S = (I['rsi2'] > 100 - th) & (c < I['e200']) & dn
    elif fam == 'squeeze':
        sq = pd.Series(I['bbw_pct']).shift(1).values < p['pct']
        L = sq & (c > I['bbu']); S = sq & (c < I['bbl'])
    elif fam == 'emax':
        a, b = I[f"e{p['f']}"], I[f"e{p['s']}"]; x = a > b; px = np.r_[x[0], x[:-1]]
        L = x & ~px; S = ~x & px
    if p.get('filt') == 'ema200' and fam in ('donch', 'squeeze'):
        L &= up; S &= dn
    if p.get('side') == 'long': S[:] = False
    L[:210] = False; S[:210] = False
    return np.where(L, 1, np.where(S, -1, 0)).astype(np.int8)

@njit(cache=True)
def run(o, h, l, c, a, sma5, sig, slm, mode, R, trail, H, barh, fee, fund8):
    # mode 0 = TP fixe R, 1 = trailing chandelier trail*ATR, 2 = sortie retour moyenne (clôture au-delà SMA5)
    n = len(c); out = np.zeros((n, 8)); k = 0; i = 0
    while i < n - 2:
        s = sig[i]
        if s == 0:
            i += 1; continue
        e = o[i+1]; risk = slm * a[i]
        if risk <= 0 or risk / e < 0.002:
            i += 1; continue
        sl = e - s * risk; tp = e + s * R * risk; ext = e; j = i + 1; res = 0.0; done = False
        while j < n and j <= i + H:
            if s == 1:
                if l[j] <= sl:
                    res = (sl - e) / risk; done = True
                elif mode == 0 and h[j] >= tp:
                    res = R; done = True
            else:
                if h[j] >= sl:
                    res = (e - sl) / risk; done = True
                elif mode == 0 and l[j] <= tp:
                    res = R; done = True
            if done: break
            if mode == 1:
                if s == 1:
                    ext = max(ext, c[j]); sl = max(sl, ext - trail * a[j])
                else:
                    ext = min(ext, c[j]); sl = min(sl, ext + trail * a[j])
            if mode == 2 and ((s == 1 and c[j] > sma5[j]) or (s == -1 and c[j] < sma5[j])):
                res = s * (c[j] - e) / risk; done = True; break
            j += 1
        if not done:
            j = min(j, n - 1); res = s * (c[j] - e) / risk
        held = (j - i) * barh
        cost = 2 * fee * e / risk + (fund8 * held / 8 * e / risk if s == 1 else 0.0)
        out[k, 0] = i; out[k, 1] = j; out[k, 2] = s; out[k, 3] = res; out[k, 4] = cost; out[k, 5] = res - cost; out[k, 6] = e; out[k, 7] = risk
        k += 1; i = j + 1   # une position à la fois par crypto
    return out[:k]

def trades(I, fam, p, ex, barh):
    sig = signals(I, fam, p)
    mode, R, trail = ex
    H = p.get('H', 60)
    t = run(I['o'], I['h'], I['l'], I['c'], I['atr'], I['sma5'], sig, p['slm'], mode, R, trail, H, barh, FEE, FUND8H)
    df = pd.DataFrame(t, columns=['i', 'j', 'side', 'r', 'cost', 'net', 'e', 'risk'])
    df['t_in'] = I['t'][df.i.astype(int) + 1]; df['t_out'] = I['t'][df.j.astype(int)]
    return df

GRID = []
for N, filt, side, slm in itertools.product((20, 55), ('none', 'ema200'), ('both', 'long'), (2, 3)):
    GRID.append(('donch', dict(N=N, filt=filt, side=side, slm=slm)))
for th, side, slm in itertools.product((5, 10, 20), ('both', 'long'), (2, 3)):
    GRID.append(('pullback', dict(th=th, side=side, slm=slm, H=10)))
for pct, filt, side in itertools.product((0.1, 0.2), ('none', 'ema200'), ('both', 'long')):
    GRID.append(('squeeze', dict(pct=pct, filt=filt, side=side, slm=2)))
for (f, s), side in itertools.product(((20, 100), (50, 200)), ('both', 'long')):
    GRID.append(('emax', dict(f=f, s=s, side=side, slm=3)))
EXITS = {'tp1.5': (0, 1.5, 0), 'tp2': (0, 2.0, 0), 'tp3': (0, 3.0, 0), 'trail3': (1, 99, 3.0), 'trail5': (1, 99, 5.0), 'mr': (2, 99, 0)}

def research(folder, barh, split):
    data = {f.split('/')[-1][:-8]: prep(pd.read_parquet(f).reset_index(drop=True)) for f in sorted(glob.glob(f'{folder}/*.parquet'))}
    rows, store = [], {}
    for fam, p in GRID:
        for exn, ex in EXITS.items():
            if exn == 'mr' and fam != 'pullback': continue
            if fam == 'pullback' and exn in ('trail3', 'trail5', 'tp3'): continue
            allt = []
            for sym, I in data.items():
                df = trades(I, fam, p, ex, barh); df['sym'] = sym; allt.append(df)
            T = pd.concat(allt); key = f"{fam}|{p}|{exn}"; store[key] = T
            tr = T[T.t_in < np.datetime64(split)]; te = T[T.t_in >= np.datetime64(split)]
            bysym = T.groupby('sym').net.mean()
            rows.append(dict(key=key, fam=fam, exit=exn, n=len(T), n_te=len(te), wr=(T.net > 0).mean()*100,
                             r_tr=tr.net.mean(), r_te=te.net.mean(), r_gross=T.r.mean(), coins_pos=(bysym > 0).sum(),
                             tot_tr=tr.net.sum(), tot_te=te.net.sum()))
    return pd.DataFrame(rows), store, data
