# Méthodologie de recherche

## 1. Statut de chaque chiffre

Toute valeur stockée ou affichée porte un statut, sans exception :

| Statut | Sens | Exemple |
|---|---|---|
| `observed` | Observation publiée par une source primaire | Dette publique/PIB France 2024, FMI WEO |
| `observed_estimate` | Estimation statistique publiée par une institution | Part du top 10 % dans la richesse mondiale (WID) |
| `official_projection` | Prévision d'une institution | Croissance mondiale 2027, FMI |
| `derived` | Calcul GFIC sur des données observées, formule documentée | Écart de crédit, taux effectif |
| `assumption` | Hypothèse posée par le GFIC, justifiée dans le registre | Taux de diffusion de l'IA dans le scénario A |
| `model_output` | Sortie d'un modèle versionné | Probabilité de crise à 24 mois |
| `missing` | Donnée absente : jamais remplacée par une valeur inventée | — |

L'interface affiche ce statut sur chaque graphique (historique / projeté / hypothèse).

## 2. Dates
Chaque observation stocke la **date d'observation** (période couverte), la **date de publication** et la **date de récupération**. Les instantanés (`data/snapshots/AAAA-MM-JJ/`) gèlent l'état des données à chaque ingestion, pour que le backtest n'utilise que ce qui était connu à la date simulée.

## 3. Révisions et millésimes
- Les séries révisées (PIB, dette) sont stockées par millésime quand la source le permet (FMI WEO : un millésime par édition ; ALFRED pour la FRED).
- À défaut, le backtest applique un **délai de publication** prudent par indicateur (ex. crédit BIS : 2 trimestres ; WEO : 6 mois) et le signale comme limite.

## 4. Règles de causalité
- Les modèles d'alerte estiment des **associations prédictives**, pas des causes. Les explications de signaux citent les mécanismes documentés (littérature) et la contribution statistique, sans prétendre à la causalité.
- Les scénarios relient des hypothèses à des mécanismes explicites (identité de la dette, accumulation de patrimoine, fonction de production) : leurs sorties sont conditionnelles à ces hypothèses.

## 5. Incertitude
- Toute projection est publiée avec une distribution (P10, P50, P90) issue de simulations, plus une analyse de sensibilité (tornado) sur les hypothèses principales.
- Les poids des scénarios sont des jugements explicites, séparés des sorties des modèles.
- La **confiance dans un modèle** (performance hors échantillon) n'est jamais présentée comme la **probabilité d'un événement**.

## 6. Scores de risque
Chaque score suit la même chaîne documentée dans `backend/gfic/models/radar.py` :
1. transformation de chaque indicateur en percentile historique propre au pays (et percentile transversal) ;
2. orientation (un percentile haut = plus de vulnérabilité) ;
3. agrégation pondérée par famille avec poids configurables ;
4. **calibration** : le score composite n'est converti en probabilité que par un modèle d'alerte validé hors échantillon ; sinon il reste un score, affiché comme tel.

## 7. Qualité des données
Score qualité (0-100) par série = moyenne pondérée de :
complétude (35 %), fiabilité de la source (25 %), fraîcheur (20 %), comparabilité (10 %), cohérence historique (10 %, sauts non expliqués et ruptures de série). Une série sous 60 est exclue des calculs critiques (alerte précoce, stress tests) et marquée comme telle.

## 8. Preuves contradictoires
Quand deux sources divergent (ex. dette publique FMI vs BIS), les deux sont conservées, l'écart est affiché et la source retenue par défaut est justifiée dans le registre de provenance.

## 9. Sources prioritaires
FMI, BIS, Banque mondiale, OCDE, FRED, BCE, Eurostat, WID, FSB, ONU, OIT, AIE, instituts nationaux ; puis littérature à comité de lecture (Laeven & Valencia, Jordà-Schularick-Taylor, Reinhart-Rogoff, Drehmann-Juselius). Les sources commerciales (CDS, notations, EMBI, Preqin) sont cataloguées mais exclues des calculs tant qu'aucune licence n'est fournie.
