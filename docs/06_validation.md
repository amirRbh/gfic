# Cadre de validation

## Tests automatisés (CI)
- **Connecteurs** : chaque connecteur est testé sur des réponses enregistrées au format exact de l'API (tests `test_ingestion.py`) : parsing, gestion des valeurs manquantes, erreurs HTTP, provenance.
- **Qualité** : règles de validation (bornes plausibles, sauts > 5 σ, doublons, périodes futures, unités) testées sur des cas pathologiques.
- **Modèles** : propriétés mathématiques (l'identité de la dette se vérifie à 1e-9 ; conservation du patrimoine total dans le modèle de distribution hors flux ; contagion sans choc = aucune perte ; probabilités dans [0, 1] et matrices de transition stochastiques).
- **Absence de fuite temporelle** : un test vérifie que le backtest n'utilise aucune observation postérieure à la date simulée (décalages de publication inclus).

## Backtest historique (M1)
- Horizons : 12, 24 et 36 mois avant chaque crise.
- Walk-forward, fenêtre croissante, premier point de prévision 1995.
- Métriques : AUC-ROC, score de Brier, précision/rappel au seuil qui minimise la perte d'utilité d'Alessi-Detken (μ = 0,5), ratio bruit/signal, délai moyen d'anticipation, calibration (fiabilité par déciles).
- Robustesse : par région, par type de crise, avant/après 2008, avec et sans les pays BIS.
- **Comparaison obligatoire** au benchmark (écart de crédit > 10 pts) et à une fréquence historique naïve.

## Validation des scénarios
- Rétro-projection : la dynamique du régime central lancée en 1995 doit reproduire l'ordre de grandeur des trajectoires observées 1995-2025 (dette publique mondiale, croissance) ; l'écart est publié.
- Les hypothèses du registre sont revues à chaque édition du WEO.

## Critères d'acceptation par phase
| Phase | Critère |
|---|---|
| 2 — Données | ≥ 90 % des indicateurs `api` ingérés sans erreur ; score qualité calculé pour chaque série |
| 3 — Crises | ≥ 50 épisodes, schéma validé, dates cohérentes avec Laeven & Valencia quand elles s'y trouvent |
| 4 — Modèles | Tests unitaires verts ; backtest M1 publié avec comparaison au benchmark |
| 5 — Scénarios | Trajectoires 2027-2056 avec intervalles, sensibilités, transitions et queues de risque |
| 6 — Frontend | Chaque graphique affiche unité, période, source, mise à jour, statut et hypothèses ; état « donnée manquante » visible |
