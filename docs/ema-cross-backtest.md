# Backtest croisement EMA 50/200 — crypto perps, 0 frais (7 déc 2026)

12 perps Binance. Intraday (5m/15m/1h/4h) : nov 2023 → oct 2026. 1d : 2020 → nov 2026.
Signal à la clôture, exécution à l'ouverture suivante. « L/S » = toujours en position (inverse au croisement), « Long » = long seulement.

| UT | Mode | Trades | Winrate | Profit factor | Gain médian/crypto | Cryptos gagnantes | DD moyen |
|---|---|---|---|---|---|---|---|
| 5m | L/S | 22 705 | 27 % | 1,0 | +1 % | 6/12 | 67 % |
| 5m | Long | 11 352 | 27 % | 1,1 | +68 % | 9/12 | 56 % |
| 15m | L/S | 7 506 | 28 % | 1,1 | −0 % | 6/12 | 70 % |
| 15m | Long | 3 750 | 27 % | 1,2 | +48 % | 11/12 | 59 % |
| 1h | L/S | 1 910 | 28 % | 1,1 | −20 % | 3/12 | 68 % |
| 1h | Long | 955 | 28 % | 1,4 | +44 % | 7/12 | 58 % |
| 4h | L/S | 429 | 32 % | 1,7 | +93 % | 9/12 | 58 % |
| 4h | Long | 214 | 29 % | 2,3 | +55 % | 11/12 | 41 % |
| 1d | L/S | 141 | 38 % | 3,6 | +287 % | 6/12 | 96 % |
| 1d | Long | 69 | 38 % | 8,8 | +370 % | 9/12 | 42 % |

Verdict : en intraday (5m-1h), pas d'avantage (PF ≈ 1, et les frais le rendraient perdant : 22 700 trades en 5m). En 4h/1d, ça marche (suivi de tendance de plusieurs jours/semaines), long-only meilleur. Mais drawdowns de 40-60 % → incompatible tel quel avec une prop firm (perte max 5 %, journalière 3 %). Utilisable comme filtre de tendance, pas comme stratégie seule.
