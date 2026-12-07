# Backtest supports / résistances — crypto perps (7 déc 2026)

12 perps Binance, nov 2023 → oct 2026 (1d : 2020 →). Niveau S/R = ≥ 2 pivots (5 bougies de chaque côté) à moins de 0,3 ATR. SL = niveau ∓ 0,5 ATR, TP = 2R (seuil de rentabilité à 2R : 33,3 % de réussite). Pas de lookahead (pivots connus après confirmation). Frais 0,05 %/côté pour la colonne « avec frais ».

| UT | Rebond WR | Rebond R (0 frais / frais) | Cassure WR | Cassure R (0 / frais) | Retest WR | Retest R (0 / frais) |
|---|---|---|---|---|---|---|
| 5m | 49 % | +0,47 / −0,13 | 33 % | −0,01 / −0,41 | 25 % | −0,26 / −0,85 |
| 15m | 48 % | +0,44 / +0,02 | 33 % | −0,01 / −0,26 | 25 % | −0,24 / −0,65 |
| 1h | 47 % | +0,42 / +0,20 | 35 % | +0,04 / −0,08 | 27 % | −0,21 / −0,41 |
| 4h | 45 % | +0,35 / +0,26 | 35 % | +0,04 / −0,02 | 25 % | −0,24 / −0,33 |
| 1d | 46 % | +0,39 / +0,36 | 37 % | +0,12 / +0,10 | 31 % | −0,08 / −0,11 |

Contrôle : des niveaux placés AU HASARD donnent le même « rebond » (1h : 44 % WR, +0,33R ; 4h : 44 %, +0,33R). → Le rebond n'a rien à voir avec le S/R : c'est un artefact des ordres limites remplis sur les mèches (et un peu de retour à la moyenne court terme). Pas fiable.
Cassure : ≈ 0 sauf un léger + en 1d. Retest après cassure : nettement perdant (le prix revient souvent dans le niveau : fausses cassures).
Verdict : le S/R mécanique seul ne donne pas d'avantage. À utiliser comme zone de contexte + confirmation (sweep / CHoCH), pas comme signal.
