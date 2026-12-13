# Spécifications des modèles

Chaque modèle vit dans `backend/gfic/models/`, porte une version (`MODEL_VERSION`) et écrit ses exécutions dans `model_run`. Aucun modèle unique ne produit toutes les prévisions.

## M1 — Alerte précoce (`early_warning.py`)
- **Question** : probabilité qu'une crise (bancaire, de change, souveraine) **commence** dans un pays dans les 12, 24 ou 36 mois.
- **Unité** : pays-année (panel annuel ; trimestriel pour les 44 économies BIS en v2).
- **Cible** : début de crise Laeven & Valencia (2018), complété par JST et la base GFIC pour 2018-2026. Les années de crise en cours et les 2 années suivantes sont exclues de l'échantillon (biais post-crise, Bussière & Fratzscher 2006).
- **Variables** (décalées du délai de publication) : écart de crédit, croissance réelle du crédit sur 3 ans, DSR, écart des prix immobiliers, solde courant, réserves/PIB, dette court terme/réserves, écart du TCER, dette publique/PIB, inflation, croissance du PIB, taux réel, conditions mondiales (pente US, dollar, VIX).
- **Modèles comparés** : (0) benchmark = seuil d'écart de crédit > 10 pts (BIS) ; (1) logit régularisé ; (2) forêt aléatoire ; (3) XGBoost ; (4) modèle de survie de Cox (temps jusqu'à la crise).
- **Validation** : walk-forward à fenêtre croissante (entraînement jusqu'à T−h, prévision de T) ; métriques AUC, Brier, précision, rappel, ratio bruit/signal, délai d'anticipation, courbe de calibration.
- **Règle de déploiement** : un modèle n'est publié comme prédictif que s'il bat le benchmark en AUC **et** en Brier hors échantillon sur au moins deux régimes (avant / après 2008). Sinon l'interface montre le benchmark.

## M2 — Soutenabilité de la dette (`debt.py`)
- Identité : `d(t) = (1+r)/(1+g) · d(t−1) − pb(t) + sfa(t)`.
- `r` effectif converge vers le taux de marché selon la maturité moyenne : `r_eff(t) = r_eff(t−1) + (r_marché(t) − r_eff(t−1)) / maturité`.
- La part en devises est revalorisée par la variation du change.
- **Stress tests** (FMI MAC SRDSF, simplifiés) : taux +200 pb ; croissance −1 σ pendant 2 ans ; choc combiné ; dépréciation de 30 % ; choc de refinancement (+400 pb sur la part arrivant à échéance) ; passifs conditionnels +10 % du PIB ; vieillissement (+0,15 pt de PIB de dépenses par an) ; choc énergétique (−1 pt de croissance, +2 pts d'inflation) ; choc géopolitique combiné.
- **Éventail stochastique** : 10 000 tirages de chocs conjoints (g, r, pb) par bootstrap par blocs sur l'historique du pays.
- **Sorties** : trajectoires, P(dette > seuil), solde primaire stabilisant, besoins de financement bruts. Ratio de dette ≠ soutenabilité : le module affiche maturité, devise, base d'investisseurs et capacité budgétaire à côté.

## M3 — Distribution de la richesse (`wealth.py`)
- Groupes : 50 % du bas, 40 % du milieu, 9 % suivants, top 1 % (dont top 0,1 %).
- Dynamique : `W(i,t+1) = W(i,t)·(1 + r(i,t)) + S(i,t) + T(i,t)` avec r par groupe = rendement pondéré par la composition de patrimoine (logement, actions, dépôts, entreprises), S = taux d'épargne × revenu du groupe, T = transferts nets (héritage, impôts sur le patrimoine).
- Le revenu du travail dépend de la part du travail (canal IA) ; le revenu du capital du rendement des actifs.
- Conditions initiales : parts WID (monde : top 10 % = 75 %, milieu 40 % = 23 %, bas 50 % = 2 %, top 1 % = 37 %, WIR 2026), remplacées par les séries WID par pays dès l'ingestion.
- Projections 2030, 2040, 2050, 2056 par scénario et par trajectoire technologique.

## M4 — Productivité technologique (`technology.py`)
- Trois trajectoires : (A) gains diffus, (B) adoption inégale et concentration du capital, (C) automatisation disruptive.
- Diffusion en courbe logistique (adoption = 1/(1+e^{−k(t−t0)})) ; gain de PGF = adoption × gain potentiel ; effet sur la part du travail selon le degré de substitution ; déplacement d'emploi = exposition × adoption × taux de substitution (et non exposition seule).

## M5 — Contagion financière (`contagion.py`)
- Réseau pondéré (pays ou institutions) à partir des créances BIS.
- Algorithme : apurement d'Eisenberg-Noe, puis ventes forcées (impact de prix linéaire sur un actif commun), retraits de financement quand le capital passe sous un seuil, et dépréciation des garanties.
- Sorties : pertes en capital par nœud, nombre de défauts, tours de contagion, indice de vulnérabilité DebtRank.

## M6 — Prévision macroéconomique (`macro.py`, v2)
- Court terme : VAR bayésien (a priori de Minnesota) et modèle à facteurs dynamiques sur données mensuelles. Long terme : modèle de croissance (Solow augmenté de la démographie ONU et de la PGF). Comparés à une marche aléatoire et aux prévisions du FMI.

## M7 — Transition de scénarios (`scenarios.py`)
- Trois régimes (A optimiste, B central, C pessimiste) reliés par une chaîne de Markov annuelle à matrice de transition explicite.
- Dans chaque régime, une dynamique macro (croissance, inflation, taux réel, énergie) cohérente alimente M2 (dette), M3 (richesse) et M4 (technologie).
- Queues de risque : sauts de Poisson (pandémie, guerre entre grandes puissances, crise souveraine majeure, rupture cryptographique quantique, cyberattaque systémique, choc climatique), avec intensités documentées dans le registre d'hypothèses.
- Sorties : trajectoires annuelles 2027-2056 (P10, P50, P90), points de comparaison 2030, 2035, 2040, 2045, 2050, 2056, sensibilités (tornado).

## Radar systémique (`radar.py`)
- Dix sous-scores par pays (souverain, bancaire, crédit privé, change, valorisation, liquidité, concentration de richesse, disruption technologique, géopolitique, énergie) en percentiles historiques.
- Indicateur d'accélération = variation du percentile sur 4 trimestres.
- Poids configurables ; un score composite n'est jamais affiché comme une probabilité.

## Intelligence d'investissement (`investment.py`)
- Chaque thèse = mécanisme économique, données d'appui (indicateurs du catalogue), dépendance aux scénarios, considérations de valorisation, risques, contre-arguments et niveau de confiance. Aucun signal d'achat ou de vente.
