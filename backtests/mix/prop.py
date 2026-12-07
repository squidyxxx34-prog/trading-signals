"""Simulateur Hyro Core sur une liste de trades (équité marquée toutes les 4 h, latent inclus).
Règles : objectif +10 %, perte max 5 % statique (pire point intrabougie), perte jour 3 % depuis l'équité de 00:00 UTC
(latent inclus), aucun jour ne compte pour plus de 40 % de l'objectif, 4 jours de trading min.
Risque fixe = r % du capital initial par trade, maxpos positions simultanées, 1 position max par crypto."""
import glob, numpy as np, pandas as pd

H4 = {f.split('/')[-1][:-8]: pd.read_parquet(f).set_index('t') for f in glob.glob('pq4h/*.parquet')}
GRID = H4['BTCUSDT'].index

def paths(T):
    """Pour chaque trade : indices de bougies 4h sur la grille, R latent à la clôture et au pire point."""
    P = []
    for tr in T.itertuples():
        d = H4[tr.sym]; t0 = pd.Timestamp(tr.t_in).tz_localize('UTC') if pd.Timestamp(tr.t_in).tzinfo is None else pd.Timestamp(tr.t_in); t1 = pd.Timestamp(tr.t_out).tz_localize('UTC') if pd.Timestamp(tr.t_out).tzinfo is None else pd.Timestamp(tr.t_out)
        if t1 - t0 >= pd.Timedelta('1D') and (t1.hour == 0 and t1.minute == 0) and tr.barh == 24:
            t1 = t1 + pd.Timedelta('20h')  # trade 1d : la sortie a lieu pendant la journée de t1
        seg = d.loc[t0:t1]
        if len(seg) == 0: continue
        s, e, rk = tr.side, tr.e, tr.risk
        cl = s * (seg.c.values - e) / rk
        wo = np.maximum(s * ((seg.l.values if s == 1 else seg.h.values) - e) / rk, -1.0)
        cl[-1] = tr.net; wo[-1] = min(wo[-1], tr.net)
        gi = GRID.get_indexer(seg.index)
        ok = gi >= 0
        P.append((gi[ok][0], gi[ok], cl[ok], wo[ok], tr.sym))
    return sorted(P, key=lambda x: x[0])

DAY = np.array([(t.hour == 0) for t in GRID])
DAYID = np.cumsum(DAY)

def mult(eq, scale):
    if scale == 'anti': return min(max(1 + eq / 0.05, 0.5), 2.0)
    if scale == 'buffer': return min(max((eq + 0.05) / 0.05, 0.3), 1.5)
    if scale == 'combo': return min(max((eq + 0.05) / 0.05, 0.3), 2.0) * (0.6 if eq > 0.07 else 1.0)
    return 1.0

def sim(P, start_idx, horizon_bars, r, maxpos, target=0.10, maxloss=0.05, dayloss=0.03, cap=0.4, mindays=4, scale='flat'):
    """Renvoie (statut, jours) : 1 validé, -1 perdu, 0 en cours."""
    end = min(start_idx + horizon_bars, len(GRID))
    trades = [p for p in P if start_idx <= p[0] < end]
    open_ = []; realized = 0.0; eq_day_start = 0.0; eq_prev = 0.0; daypnl = {}; k = 0
    cur_day = DAYID[start_idx]
    for b in range(start_idx, end):
        if DAYID[b] != cur_day:
            cur_day = DAYID[b]
        # nouvelles entrées
        while k < len(trades) and trades[k][0] == b:
            p = trades[k]; k += 1
            if len(open_) < maxpos and all(o[4] != p[4] for o in open_):
                open_.append(p + (mult(eq_prev, scale),))
        # équité à la clôture et au pire point
        if DAY[b] and b > start_idx:
            eq_day_start = eq_prev
        rb = realized; lat = 0.0; worst = 0.0; still = []
        for p in open_:
            pos = np.searchsorted(p[1], b)
            if pos >= len(p[1]) or p[1][pos] != b:
                still.append(p); continue
            rr = r * p[5]
            worst += rr * p[3][pos]
            if pos == len(p[1]) - 1:
                realized += rr * p[2][pos]
            else:
                lat += rr * p[2][pos]; still.append(p)
        open_ = still
        eq = realized + lat; eq_worst = rb + worst
        eq_prev = eq
        d = DAYID[b]; daypnl[d] = eq - eq_day_start
        if eq_worst <= -maxloss or eq_worst - eq_day_start <= -dayloss:
            return -1, (b - start_idx) / 6
        counted = sum(min(v, cap * target) for v in daypnl.values())
        active_days = sum(1 for v in daypnl.values() if abs(v) > 1e-9)
        if counted >= target and active_days >= mindays and not open_:
            return 1, (b - start_idx) / 6
        if counted >= target and active_days >= mindays:
            # objectif atteint : on ferme tout au prix actuel (le bot coupe) -> validé
            return 1, (b - start_idx) / 6
    return 0, (end - start_idx) / 6

def campaign(P, t_from, t_to, r, maxpos, days=150, step_days=3, scale='flat', until=None):
    i0 = GRID.searchsorted(pd.Timestamp(t_from, tz='UTC')); i1 = GRID.searchsorted(pd.Timestamp(t_to, tz='UTC'))
    iu = GRID.searchsorted(pd.Timestamp(until, tz='UTC')) if until else None
    res = [sim(P, s, (iu - s) if iu else days * 6, r, maxpos, scale=scale) for s in range(i0, i1, step_days * 6)]
    st = np.array([x[0] for x in res]); dd = np.array([x[1] for x in res])
    return dict(n=len(st), ok=(st == 1).mean() * 100, ko=(st == -1).mean() * 100, run=(st == 0).mean() * 100,
                days_ok=np.median(dd[st == 1]) if (st == 1).any() else np.nan)

def curve(P, r, maxpos, t_from=None):
    """Équité complète (sans règles) pour rendement / DD."""
    i0 = 0 if t_from is None else GRID.searchsorted(pd.Timestamp(t_from, tz='UTC'))
    open_ = []; realized = 0.0; eqs = []; k = 0
    trades = [p for p in P if p[0] >= i0]
    for b in range(i0, len(GRID)):
        while k < len(trades) and trades[k][0] == b:
            p = trades[k]; k += 1
            if len(open_) < maxpos and all(o[4] != p[4] for o in open_): open_.append(p)
        lat = 0.0; still = []
        for p in open_:
            pos = np.searchsorted(p[1], b)
            if pos >= len(p[1]) or p[1][pos] != b: still.append(p); continue
            if pos == len(p[1]) - 1: realized += r * p[2][pos]
            else: lat += r * p[2][pos]; still.append(p)
        open_ = still; eqs.append(realized + lat)
    e = pd.Series(eqs, index=GRID[i0:])
    return e
