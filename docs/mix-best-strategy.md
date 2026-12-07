# Recherche « mix » — meilleure stratégie à automatiser (7 déc 2026)

12 perps Binance (BTC ETH SOL BNB XRP DOGE ADA AVAX LINK LTC SUI HYPE), données jusqu'au 6 déc 2026 (krach inclus).
Frais 0,06 %/côté + funding 0,01 %/8 h payé par les longs. SL sur chaque trade (règle Hyro). Une position max par crypto.
352 configs : cassure Donchian 20/55, repli RSI2 dans la tendance, squeeze Bollinger, croisement EMA 20/100 et 50/200 ;
filtre EMA200 oui/non ; long seul / long+short ; SL 2-3 ATR ; sorties TP 1,5/2/3R, trailing 3/5 ATR, retour moyenne.
Train / test : 4h = jan 2024 → juin 2025 / juil 2025 → déc 2026 ; 1d = 2020-2024 / 2025-2026.

## Ce qui marche (trade par trade, après frais)
| Config | Trades | Winrate | R/trade train | R/trade test | Cryptos + |
|---|---|---|---|---|---|
| **C1** 4h cassure 55 bougies, long seul si EMA50>EMA200, SL 2 ATR, trailing 5 ATR | 400 | 28 % | +0,45 | +0,41 | 12/12 |
| **C3** 1d cassure 55 jours, long+short, SL 2 ATR, trailing 5 ATR | 374 | 36 % | +0,94 | +0,38 | 10/12 |
| 4h croisement EMA 50/200 long, trailing 5 | 200 | 37 % | +0,24 | +0,34 | 9/12 |
Mort : repli RSI2 (≤ 0), squeeze ≈ 0, tout ce qui est en TP court. Seul le suivi de tendance avec trailing large tient.

## ⭐ Retenue : M1 = C1 + C3, risque 0,25 % par trade, 3 positions max
Hyro Core simulé (objectif 10 %, perte max 5 %, perte jour 3 % latent inclus, règle 40 %, 4 jours min), départ tous les 3 jours, sans limite de temps :
- 2024-25 (choix des réglages) : **75 % validé / 0 % perdu**, ~5,5 mois médians.
- 2025-26 (test) : **81 % validé / 0 % perdu** (19 % encore en cours au 6 déc), ~7,5 mois médians.
- Rendement 2024 → déc 2026 : +27,7 % (2024 +17,6 / 2025 +1,3 / 2026 +8,8), DD max −7 %, pire jour −2,2 %.
- Activité : ~3,7 trades/semaine, durée médiane 3 j (4h) / 27 j (1d). 28-41 % de gagnants, gros gagnants jusqu'à +25R.
Version plus rapide : risque 0,4 % + taille réduite sous 0 → 78 % / 8 % (train), 62 % / 26 % (test), ~4-6 mois.
Comparaison : bot V9/V10 « One Trade a Day » ≈ 41 % validé / 15-25 % perdu en 150 j.

## ⚠️ Limites
- Lent (5-8 mois) : n'aide pas pour un challenge en 1 mois.
- L'avantage de C1 baisse en 2026 (+0,16 R/trade) ; C3 négatif en 2025 → les deux se compensent, c'est le but du mix.
- Pire jour −2,8 % avec 4 positions : 3 positions max obligatoire (limite jour 3 %).
- Biais de survie (cryptos actuelles), limite de temps Hyro à vérifier.

## Sauvegarde
Config M1 sauvegardée : `backtests/mix/m1_config_BON.json` (LE BON pour Hyro Core sans limite de temps).

## Objectif « validé en 1 mois » (7 déc 2026, `prop_1m.py`, `retry_1m.py`)
7 mix (M1, M1 + shorts 4h, M1 + cassure 20, tout ensemble, version rapide…) × risque 0,75-3 % × 2-6 positions × mise fixe/adaptée, 30 jours, départ tous les 2 jours.
- Plafond : **~15 % validé en 30 jours** sur un seul challenge, quel que soit le réglage. Plus de risque = surtout plus de comptes perdus (2 % : 10-13 % validé / 70-78 % perdu).
- Meilleur réglage 1 mois : **M1 + shorts 4h (cassure 55 en tendance baissière), risque 0,75 %, 3 positions** → 1 challenge : 15 % validé / 59 % perdu (train), 20 / 58 (test) ; en rachetant après chaque échec dans le mois : **18 % (2024-25) / 20 % (2025-26)**, 1,6 challenge acheté en moyenne (2 dans 9 cas sur 10).
- Le plus prudent en 1 mois : M1 + shorts 4h, 1 %, 2 positions, mise adaptée → 15 % validé / 22-26 % perdu, le reste continue (bascule en M1 0,25 % après le mois).
- Conclusion : la tendance est trop lente pour valider en 1 mois de façon fiable ; ~1 chance sur 5 au mieux.
