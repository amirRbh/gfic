# Catalogue des indicateurs macro-financiers

158 indicateurs, 10 familles. Généré par `research/build_catalogue.py` (source de vérité : `research/indicators.yaml`).

Priorité = 0,35 × pertinence + 0,25 × valeur prédictive + 0,25 × disponibilité + 0,15 × comparabilité (notes 1-5).
Les connecteurs `paid` et `file` ne sont jamais appelés automatiquement ; un code marqué « à confirmer » est vérifié à la première ingestion.


## 1. Dette publique et privée (19)

### `private_credit_gdp` — Crédit total au secteur privé non financier / PIB  ·  priorité 4.75

- **Définition** : Prêts et titres de dette de toutes sources (banques, marchés, étranger) aux ménages et sociétés non financières.
- **Interprétation** : Variable centrale de la littérature (Schularick & Taylor 2012) : l'expansion rapide du crédit précède les crises bancaires.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : 44 économies · **Historique** : 1940s+ selon pays · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Total credit statistics · **Accès** : `bis` / `WS_TC/Q.{CC}.P.A.M.770.A`
- **Limites** : Couverture limitée aux grandes économies.
- **Mise à jour** : Trimestrielle (~4 mois de délai)
- **Notes** : pertinence 5, disponibilité 4, prédictif 5, comparabilité 5

### `household_debt_gdp` — Dette des ménages / PIB  ·  priorité 4.5

- **Définition** : Crédit total aux ménages et ISBLSM.
- **Interprétation** : Vulnérabilité immobilière et consommation ; signal de long terme (Mian & Sufi).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : 44 économies · **Historique** : 1950s+ selon pays · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Total credit statistics · **Accès** : `bis` / `WS_TC/Q.{CC}.H.A.M.770.A`
- **Limites** : Couverture limitée.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 5

### `gov_debt_gdp` — Dette publique brute / PIB  ·  priorité 4.35

- **Définition** : Dette brute des administrations publiques en % du PIB nominal.
- **Interprétation** : Mesure le stock à refinancer ; ne dit rien à elle seule de la soutenabilité (taux, maturité, devise).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1980+ (WEO), 1800+ via Historical Public Debt Database · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO / Historical Public Debt Database · **Accès** : `imf_datamapper` / `GGXWDG_NGDP`
- **Limites** : Définitions nationales hétérogènes (périmètre des APU, valorisation).
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 4

### `fiscal_balance_gdp` — Solde budgétaire / PIB  ·  priorité 4.35

- **Définition** : Capacité (+) ou besoin (−) de financement des APU.
- **Interprétation** : Flux qui alimente la dette ; un déficit persistant hors récession signale un problème structurel.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `GGXCNL_NGDP`
- **Limites** : Mesures ponctuelles et révisions fréquentes.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 4

### `nfc_debt_gdp` — Dette des sociétés non financières / PIB  ·  priorité 4.35

- **Définition** : Crédit total aux SNF.
- **Interprétation** : Levier des entreprises, exposé aux hausses de taux et aux chocs de profit.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : 44 économies · **Historique** : 1950s+ selon pays · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Total credit statistics · **Accès** : `bis` / `WS_TC/Q.{CC}.N.A.M.770.A`
- **Limites** : Inclut les prêts intragroupes dans certains pays.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `primary_balance_gdp` — Solde primaire / PIB  ·  priorité 4.1

- **Définition** : Solde budgétaire hors charges d'intérêts.
- **Interprétation** : Terme pb de l'identité de la dette ; l'effort nécessaire pour stabiliser la dette se lit contre (r−g).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, Fiscal Monitor · **Accès** : `imf_datamapper` / `GGXONLB_G01_GDP_PT`
- **Limites** : Mesure des intérêts parfois nette des revenus d'intérêts.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 4, prédictif 3, comparabilité 4

### `interest_exp_gdp` — Charge d'intérêts publique / PIB  ·  priorité 4.1

- **Définition** : Intérêts payés par les APU en % du PIB.
- **Interprétation** : Coût réel du stock de dette ; sa hausse évince les autres dépenses.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, Public Finances in Modern History (FPP) · **Accès** : `imf_datamapper` / `ie`
- **Limites** : Base de données des finances publiques du FMI (FPP), couverture variable selon les pays.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 3, comparabilité 4

### `effective_interest_rate` — Taux d'intérêt effectif sur la dette publique  ·  priorité 4.1

- **Définition** : Intérêts de l'année / dette de fin d'année précédente.
- **Interprétation** : Terme r de l'identité ; converge lentement vers les taux de marché selon la maturité.
- **Formule** : r_eff(t) = interest(t) / debt(t−1)
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : Calcul GFIC sur FMI WEO · **Accès** : `derived` / `interest_exp_gdp, gov_debt_gdp`
- **Limites** : Sensible aux ajustements de stock et de change.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 4, prédictif 3, comparabilité 4

### `debt_stabilizing_pb` — Solde primaire stabilisant la dette  ·  priorité 4.1

- **Définition** : Solde primaire qui maintient dette/PIB constant.
- **Interprétation** : Écart avec le solde primaire réel = effort budgétaire requis.
- **Formule** : pb* = d(t−1) × (r − g)/(1 + g)
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : Calcul GFIC · **Accès** : `derived` / `gov_debt_gdp, effective_interest_rate, nominal_gdp_growth`
- **Limites** : Hérite des incertitudes de r et g.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 4, prédictif 3, comparabilité 4

### `gov_debt_fx_share` — Part de la dette publique en devises  ·  priorité 3.95

- **Définition** : Dette publique libellée en devises étrangères / dette totale.
- **Interprétation** : Canal du « péché originel » : une dépréciation gonfle la dette.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~80 pays · **Historique** : 2000s+ · **Fréquence** : Trimestrielle
- **Source primaire** : Banque mondiale, Quarterly Public Sector Debt · **Accès** : `worldbank` / `QPSD (à confirmer)`
- **Limites** : Déclaratif, couverture inégale.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 3, prédictif 4, comparabilité 3

### `gov_debt_bis_market` — Dette publique en valeur de marché / PIB  ·  priorité 3.9

- **Définition** : Dette des APU, données BIS harmonisées.
- **Interprétation** : Comparabilité internationale meilleure que les définitions nationales.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : 44 économies · **Historique** : 1990s+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Total credit statistics · **Accès** : `bis` / `WS_TC/Q.{CC}.G.A.M.770.A`
- **Limites** : Valeur de marché ou nominale selon pays.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 5

### `interest_revenue` — Intérêts / recettes publiques  ·  priorité 3.6

- **Définition** : Part des recettes publiques absorbée par les intérêts.
- **Interprétation** : Indicateur de capacité de paiement plus parlant que dette/PIB pour les émergents.
- **Formule** : Série publiée telle quelle
- **Unité** : % recettes · **Couverture** : ~150 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, WDI · **Accès** : `worldbank` / `GC.XPN.INTP.RV.ZS`
- **Limites** : Trous dans les séries, base caisse des administrations centrales.
- **Mise à jour** : Annuelle (juillet)
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 3

### `private_debt_imf_gdd` — Dette privée (Global Debt Database) / PIB  ·  priorité 3.6

- **Définition** : Prêts et titres des ménages et SNF, base FMI.
- **Interprétation** : Couverture plus large que la BIS (pays émergents et en développement).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1950+ selon pays · **Fréquence** : Annuelle
- **Source primaire** : FMI, Global Debt Database · **Accès** : `imf_datamapper` / `PVD_LS`
- **Limites** : Couverture des titres incomplète pour les pays à faible revenu.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 3

### `debt_avg_maturity` — Maturité moyenne de la dette publique  ·  priorité 3.45

- **Définition** : Durée moyenne restant à courir de la dette négociable de l'État.
- **Interprétation** : Plus elle est longue, plus le choc de taux met du temps à passer dans r effectif.
- **Formule** : Série publiée telle quelle
- **Unité** : Années · **Couverture** : OCDE + ~30 émergents · **Historique** : 2000+ · **Fréquence** : Annuelle
- **Source primaire** : OCDE, Sovereign Borrowing Outlook ; agences de la dette · **Accès** : `file` / `Rapports OCDE / DMO`
- **Limites** : Pas d'API harmonisée.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 2, prédictif 3, comparabilité 3

### `gov_debt_nonresident` — Dette publique détenue par les non-résidents  ·  priorité 3.35

- **Définition** : Part de la dette publique détenue par des investisseurs étrangers.
- **Interprétation** : Risque d'arrêt brutal des financements (sudden stop).
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~25 avancés + ~25 émergents · **Historique** : 2004+ · **Fréquence** : Trimestrielle
- **Source primaire** : Arslanalp & Tsuda, Sovereign Investor Base (FMI) · **Accès** : `file` / `Fichier Excel FMI`
- **Limites** : Mises à jour irrégulières.
- **Mise à jour** : Semestrielle
- **Notes** : pertinence 4, disponibilité 2, prédictif 4, comparabilité 3

### `gov_net_debt_gdp` — Dette publique nette / PIB  ·  priorité 3.1

- **Définition** : Dette brute moins actifs financiers liquides des APU.
- **Interprétation** : Plus pertinente pour les pays à gros actifs (Norvège, Japon).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~120 pays · **Historique** : 1990+ selon pays · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `GGXWDN_NGDP`
- **Limites** : Couverture incomplète, définition des actifs variable.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 3

### `contingent_liabilities` — Passifs conditionnels publics  ·  priorité 2.7

- **Définition** : Garanties publiques, dette des entreprises publiques, risques bancaires implicites.
- **Interprétation** : Source fréquente de hausses de dette non anticipées (ajustements stock-flux).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : Partielle · **Historique** : Irrégulière · **Fréquence** : Annuelle
- **Source primaire** : FMI, Fiscal Monitor / Bova et al. (2016) · **Accès** : `file` / `Bases FMI ponctuelles`
- **Limites** : Pas de série harmonisée ; mesure très imparfaite.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 4, disponibilité 1, prédictif 3, comparabilité 2

### `private_credit_aum` — Encours du crédit privé (direct lending)  ·  priorité 2.7

- **Définition** : Actifs gérés par les fonds de crédit privé.
- **Interprétation** : Migration du risque hors du périmètre bancaire.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : Mondial · **Historique** : 2000+ · **Fréquence** : Annuelle
- **Source primaire** : FMI GFSR ; fournisseurs commerciaux · **Accès** : `paid` / `Preqin / PitchBook (payant)`
- **Limites** : Données propriétaires ; seules les estimations publiées par le FMI sont utilisables.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 1, prédictif 3, comparabilité 2

### `global_debt_total` — Dette mondiale totale  ·  priorité 2.5

- **Définition** : Dette des États, ménages, SNF et secteur financier, monde.
- **Interprétation** : Agrégat de contexte ; peu prédictif seul.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD / % PIB · **Couverture** : Monde, ~60 pays · **Historique** : 1999+ · **Fréquence** : Trimestrielle
- **Source primaire** : IIF, Global Debt Monitor · **Accès** : `file` / `Publication IIF (accès membres)`
- **Limites** : Données détaillées payantes ; seuls les chiffres publiés en communiqué sont utilisables.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 3, disponibilité 2, prédictif 2, comparabilité 3


## 2. Politique monétaire et liquidité (17)

### `us_10y_yield` — Rendement du Trésor US à 10 ans  ·  priorité 4.75

- **Définition** : Taux de marché du Trésor américain à 10 ans.
- **Interprétation** : Prix mondial du temps ; référence de valorisation de tous les actifs.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : États-Unis · **Historique** : 1962+ · **Fréquence** : Quotidienne
- **Source primaire** : Federal Reserve (H.15) via FRED · **Accès** : `fred` / `DGS10`
- **Limites** : Pays unique.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 5, disponibilité 5, prédictif 4, comparabilité 5

### `term_spread_us` — Pente de la courbe US (10 ans − 3 mois)  ·  priorité 4.65

- **Définition** : Écart de rendement 10 ans moins 3 mois.
- **Interprétation** : L'inversion a précédé les récessions US depuis 1970 (Estrella & Mishkin).
- **Formule** : Série publiée telle quelle
- **Unité** : points de % · **Couverture** : États-Unis · **Historique** : 1982+ · **Fréquence** : Quotidienne
- **Source primaire** : FRED · **Accès** : `fred` / `T10Y3M`
- **Limites** : Pouvoir prédictif possiblement affaibli par les QE.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 5, prédictif 5, comparabilité 5

### `policy_rate` — Taux directeur  ·  priorité 4.35

- **Définition** : Taux de politique monétaire de la banque centrale.
- **Interprétation** : Orientation monétaire ; les cycles de resserrement précèdent souvent les crises.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~40 banques centrales · **Historique** : 1946+ selon pays · **Fréquence** : Mensuelle
- **Source primaire** : BIS, Central bank policy rates · **Accès** : `bis` / `WS_CBPOL/M.{CC}`
- **Limites** : Instruments différents selon les pays.
- **Mise à jour** : Hebdomadaire
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `real_policy_rate` — Taux directeur réel  ·  priorité 4.35

- **Définition** : Taux directeur moins inflation sur 12 mois.
- **Interprétation** : Mesure du caractère restrictif ; un taux réel durablement négatif nourrit les bulles.
- **Formule** : policy_rate − cpi_inflation_yoy
- **Unité** : % · **Couverture** : ~40 pays · **Historique** : 1960+ · **Fréquence** : Mensuelle
- **Source primaire** : Calcul GFIC (BIS + IPC) · **Accès** : `derived` / `policy_rate, cpi_inflation`
- **Limites** : Inflation passée ≠ anticipée.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `cpi_inflation` — Inflation (IPC)  ·  priorité 4.35

- **Définition** : Variation annuelle de l'indice des prix à la consommation.
- **Interprétation** : Ancrage des anticipations et contrainte sur les banques centrales.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~190 pays · **Historique** : 1960+ · **Fréquence** : Mensuelle
- **Source primaire** : FMI WEO / Banque mondiale · **Accès** : `imf_datamapper` / `PCPIPCH`
- **Limites** : Paniers nationaux différents.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 4

### `nfci` — Indice des conditions financières (NFCI)  ·  priorité 4.25

- **Définition** : Indice composite de 105 indicateurs, Fed de Chicago.
- **Interprétation** : Valeur positive = conditions plus tendues que la moyenne.
- **Formule** : Série publiée telle quelle
- **Unité** : Écart-type · **Couverture** : États-Unis · **Historique** : 1971+ · **Fréquence** : Hebdomadaire
- **Source primaire** : Fed de Chicago via FRED · **Accès** : `fred` / `NFCI`
- **Limites** : Pondérations révisées.
- **Mise à jour** : Hebdomadaire
- **Notes** : pertinence 4, disponibilité 5, prédictif 4, comparabilité 4

### `usd_broad_index` — Indice large du dollar  ·  priorité 4.25

- **Définition** : Taux de change effectif nominal du dollar.
- **Interprétation** : Dollar fort = resserrement mondial des conditions financières.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : Monde · **Historique** : 2006+ · **Fréquence** : Quotidienne
- **Source primaire** : Fed via FRED · **Accès** : `fred` / `DTWEXBGS`
- **Limites** : Rupture de série en 2006.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 5, prédictif 4, comparabilité 4

### `global_liquidity_usd_credit` — Crédit en dollars aux non-résidents  ·  priorité 4.0

- **Définition** : Crédit en USD accordé aux emprunteurs hors des États-Unis (BIS GLI).
- **Interprétation** : Canal du cycle financier mondial (Rey 2013) : son retournement précède les crises émergentes.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD / % a/a · **Couverture** : Monde · **Historique** : 2000+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Global liquidity indicators · **Accès** : `bis` / `WS_GLI (à confirmer)`
- **Limites** : Agrégat mondial uniquement.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 4, prédictif 4, comparabilité 4

### `vix` — VIX  ·  priorité 4.0

- **Définition** : Volatilité implicite à 30 jours du S&P 500.
- **Interprétation** : Aversion au risque ; un VIX bas prolongé précède souvent les retournements (paradoxe de la volatilité).
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : États-Unis · **Historique** : 1990+ · **Fréquence** : Quotidienne
- **Source primaire** : CBOE via FRED · **Accès** : `fred` / `VIXCLS`
- **Limites** : Pays unique.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 5, prédictif 3, comparabilité 4

### `inflation_expect_5y5y` — Anticipations d'inflation 5 ans dans 5 ans (US)  ·  priorité 4.0

- **Définition** : Point mort d'inflation à terme.
- **Interprétation** : Ancrage de long terme ; une dérive signale une perte de crédibilité.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : États-Unis · **Historique** : 2003+ · **Fréquence** : Quotidienne
- **Source primaire** : FRED · **Accès** : `fred` / `T5YIFR`
- **Limites** : Inclut une prime de liquidité.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 5, prédictif 3, comparabilité 4

### `hy_spread_us` — Spread high yield US  ·  priorité 3.75

- **Définition** : Écart entre obligations d'entreprises spéculatives et Trésor.
- **Interprétation** : Prix du risque de crédit ; spreads très bas = complaisance.
- **Formule** : Série publiée telle quelle
- **Unité** : points de base · **Couverture** : États-Unis · **Historique** : 1996+ · **Fréquence** : Quotidienne
- **Source primaire** : ICE BofA via FRED · **Accès** : `fred` / `BAMLH0A0HYM2`
- **Limites** : Licence ICE : historique limité à 3 ans sur FRED.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 3, prédictif 4, comparabilité 4

### `ciss_ea` — CISS zone euro  ·  priorité 3.75

- **Définition** : Indicateur composite de stress systémique de la BCE.
- **Interprétation** : Capte la corrélation entre segments de marché.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice 0-1 · **Couverture** : Zone euro + pays · **Historique** : 1999+ · **Fréquence** : Quotidienne
- **Source primaire** : BCE · **Accès** : `ecb` / `CISS/D.U2.Z0Z.4F.EC.SS_CIN.IDX`
- **Limites** : Spécifique à l'Europe.
- **Mise à jour** : Hebdomadaire
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 4

### `term_spread_country` — Pente de la courbe (10 ans − court terme)  ·  priorité 3.65

- **Définition** : Taux long moins taux court, par pays.
- **Interprétation** : Signal de cycle dans les pays avancés.
- **Formule** : Série publiée telle quelle
- **Unité** : points de % · **Couverture** : OCDE · **Historique** : 1980+ · **Fréquence** : Mensuelle
- **Source primaire** : OCDE, Main Economic Indicators · **Accès** : `oecd` / `IRLTLT01 − IR3TIB01 (à confirmer)`
- **Limites** : Couverture émergents faible.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 4, comparabilité 4

### `stlfsi` — Indice de stress financier de St. Louis  ·  priorité 3.65

- **Définition** : Composite de 18 séries de taux, spreads et volatilité.
- **Interprétation** : 0 = stress normal.
- **Formule** : Série publiée telle quelle
- **Unité** : Écart-type · **Couverture** : États-Unis · **Historique** : 1993+ · **Fréquence** : Hebdomadaire
- **Source primaire** : Fed de St. Louis via FRED · **Accès** : `fred` / `STLFSI4`
- **Limites** : Pays unique.
- **Mise à jour** : Hebdomadaire
- **Notes** : pertinence 3, disponibilité 5, prédictif 3, comparabilité 4

### `cb_balance_sheet_gdp` — Bilan de la banque centrale / PIB  ·  priorité 3.35

- **Définition** : Actif total de la banque centrale en % du PIB.
- **Interprétation** : Ampleur de l'assouplissement quantitatif et de la domination budgétaire potentielle.
- **Formule** : actif_total / PIB_nominal_annualisé
- **Unité** : % PIB · **Couverture** : Fed, BCE, BoJ, BoE · **Historique** : 2002+ (Fed) · **Fréquence** : Mensuelle
- **Source primaire** : FRED (WALCL), BCE, BoJ · **Accès** : `fred` / `WALCL`
- **Limites** : Comparabilité limitée entre régimes opérationnels.
- **Mise à jour** : Hebdomadaire
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 3

### `ig_spread_us` — Spread investment grade US  ·  priorité 3.15

- **Définition** : Écart des obligations d'entreprises notées IG.
- **Interprétation** : Tension de financement des grandes entreprises.
- **Formule** : Série publiée telle quelle
- **Unité** : points de base · **Couverture** : États-Unis · **Historique** : 1996+ · **Fréquence** : Quotidienne
- **Source primaire** : ICE BofA via FRED · **Accès** : `fred` / `BAMLC0A0CM`
- **Limites** : Même limite de licence.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 3, disponibilité 3, prédictif 3, comparabilité 4

### `broad_money_growth` — Croissance de la masse monétaire large  ·  priorité 3.0

- **Définition** : Variation annuelle de M2/M3.
- **Interprétation** : Liquidité ; signal faible mais utile en régime inflationniste.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~170 pays · **Historique** : 1960+ · **Fréquence** : Mensuelle
- **Source primaire** : FMI IFS / FRED (M2SL) · **Accès** : `fred` / `M2SL`
- **Limites** : Définitions nationales.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 2, comparabilité 3


## 3. Banques et stabilité financière (13)

### `cross_border_claims` — Créances bancaires transfrontières  ·  priorité 4.35

- **Définition** : Créances des banques déclarantes BIS sur chaque pays.
- **Interprétation** : Canal de contagion internationale ; base du modèle de réseau.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : ~200 contreparties · **Historique** : 1977+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Locational/Consolidated banking statistics · **Accès** : `bis` / `WS_CBS_PUB (à confirmer)`
- **Limites** : Base nationalité vs résidence.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `systemic_banking_crisis` — Crise bancaire systémique (variable cible)  ·  priorité 4.35

- **Définition** : Indicatrice de début de crise bancaire systémique.
- **Interprétation** : Variable cible de l'alerte précoce.
- **Formule** : Série publiée telle quelle
- **Unité** : 0/1 · **Couverture** : ~165 pays · **Historique** : 1970-2017 · **Fréquence** : Annuelle
- **Source primaire** : Laeven & Valencia (2018) · **Accès** : `file` / `Base Excel FMI (WP/18/206)`
- **Limites** : Datation fondée sur l'intensité des réponses publiques ; arrêtée à 2017, à compléter.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 5, disponibilité 3, prédictif 5, comparabilité 4

### `jst_crisis` — Crise bancaire (Jordà-Schularick-Taylor)  ·  priorité 4.15

- **Définition** : Indicatrice de crise pour 18 économies avancées.
- **Interprétation** : Seconde datation pour tester la robustesse du backtest.
- **Formule** : Série publiée telle quelle
- **Unité** : 0/1 · **Couverture** : 18 pays avancés · **Historique** : 1870-2020 · **Fréquence** : Annuelle
- **Source primaire** : Macrohistory Database (JST) · **Accès** : `file` / `JSTdatasetR6.xlsx`
- **Limites** : Échantillon limité aux pays avancés.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 4, disponibilité 3, prédictif 5, comparabilité 5

### `bank_sovereign_exposure` — Exposition des banques à leur souverain  ·  priorité 3.95

- **Définition** : Titres publics domestiques détenus par les banques / actifs.
- **Interprétation** : Boucle banques-États (zone euro 2010-12).
- **Formule** : Série publiée telle quelle
- **Unité** : % actifs · **Couverture** : UE + ~30 émergents · **Historique** : 2008+ · **Fréquence** : Trimestrielle
- **Source primaire** : BCE / EBA ; FMI (Arslanalp-Tsuda) · **Accès** : `ecb` / `BSI (à confirmer)`
- **Limites** : Couverture hors UE partielle.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 5, disponibilité 3, prédictif 4, comparabilité 3

### `bank_credit_deposits` — Crédit bancaire / dépôts  ·  priorité 3.85

- **Définition** : Prêts au secteur privé sur dépôts bancaires.
- **Interprétation** : > 100 % = dépendance au financement de marché, plus volatil.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, GFDD · **Accès** : `worldbank` / `GFDD.SI.04`
- **Limites** : Mise à jour lente.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 4, comparabilité 3

### `bank_capital_assets` — Capital bancaire / actifs  ·  priorité 3.6

- **Définition** : Fonds propres sur actifs totaux non pondérés.
- **Interprétation** : Coussin d'absorption des pertes ; ratio de levier.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~140 pays · **Historique** : 2000+ · **Fréquence** : Annuelle
- **Source primaire** : FMI FSI via Banque mondiale · **Accès** : `worldbank` / `FB.BNK.CAPA.ZS`
- **Limites** : Normes comptables différentes.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 3

### `nbfi_assets_share` — Part des actifs de l'intermédiation non bancaire  ·  priorité 3.45

- **Définition** : Actifs des intermédiaires financiers non bancaires / actifs financiers totaux.
- **Interprétation** : Migration du risque vers des entités moins régulées.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : 29 juridictions · **Historique** : 2002+ · **Fréquence** : Annuelle
- **Source primaire** : FSB, Global Monitoring Report on NBFI · **Accès** : `file` / `Annexe Excel FSB`
- **Limites** : Publication annuelle, pas d'API.
- **Mise à jour** : Annuelle (décembre)
- **Notes** : pertinence 5, disponibilité 2, prédictif 3, comparabilité 3

### `tier1_rwa` — Tier 1 / actifs pondérés  ·  priorité 3.35

- **Définition** : Fonds propres de base sur actifs pondérés des risques.
- **Interprétation** : Solvabilité réglementaire.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~140 pays · **Historique** : 2005+ · **Fréquence** : Trimestrielle
- **Source primaire** : FMI, Financial Soundness Indicators · **Accès** : `imf_sdmx` / `FSI/FS_ODX_ACN_RWA (à confirmer)`
- **Limites** : Pondérations internes des banques.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 3

### `npl_ratio` — Prêts non performants / prêts bruts  ·  priorité 3.35

- **Définition** : Part des créances douteuses.
- **Interprétation** : Indicateur retardé : monte pendant la crise, pas avant.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~140 pays · **Historique** : 2000+ · **Fréquence** : Annuelle
- **Source primaire** : FMI FSI via Banque mondiale · **Accès** : `worldbank` / `FB.AST.NPER.ZS`
- **Limites** : Définitions du défaut différentes ; signal tardif.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 3

### `bank_liquid_assets` — Actifs liquides / passifs court terme  ·  priorité 3.35

- **Définition** : Liquidité bancaire.
- **Interprétation** : Résistance à une fuite des dépôts.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~140 pays · **Historique** : 2005+ · **Fréquence** : Trimestrielle
- **Source primaire** : FMI FSI · **Accès** : `imf_sdmx` / `FSI (à confirmer)`
- **Limites** : Définitions nationales.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 3, prédictif 3, comparabilité 3

### `bank_zscore` — Z-score bancaire  ·  priorité 3.25

- **Définition** : Distance au défaut du système bancaire.
- **Interprétation** : Plus bas = plus fragile.
- **Formule** : (ROA + capital/actifs) / σ(ROA)
- **Unité** : Ratio · **Couverture** : ~170 pays · **Historique** : 1990s+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, GFDD · **Accès** : `worldbank` / `GFDD.SI.01`
- **Limites** : Construit sur données comptables agrégées.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 3, comparabilité 3

### `bank_roa` — Rendement des actifs bancaires  ·  priorité 3.0

- **Définition** : Résultat net / actifs moyens.
- **Interprétation** : Rentabilité ; capacité à reconstituer le capital.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~140 pays · **Historique** : 2000+ · **Fréquence** : Annuelle
- **Source primaire** : FMI FSI / Banque mondiale GFDD · **Accès** : `worldbank` / `GFDD.EI.05`
- **Limites** : Cyclique.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 2, comparabilité 3

### `bank_concentration` — Concentration bancaire  ·  priorité 3.0

- **Définition** : Part des actifs détenus par les 3 plus grandes banques.
- **Interprétation** : Too-big-to-fail et risque de concentration.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1990s+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, GFDD · **Accès** : `worldbank` / `GFDD.OI.01`
- **Limites** : Données Bankscope/Orbis.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 2, comparabilité 3


## 4. Valorisations et levier (16)

### `credit_gap` — Écart crédit/PIB à sa tendance (credit gap)  ·  priorité 4.75

- **Définition** : Écart du ratio crédit/PIB à sa tendance HP unilatérale (λ = 400 000).
- **Interprétation** : Meilleur indicateur unique d'alerte des crises bancaires (Drehmann & Juselius 2014) ; base du coussin contracyclique (> 2 pts).
- **Formule** : gap = crédit/PIB − tendance_HP_unilatérale(λ=400 000)
- **Unité** : points de PIB · **Couverture** : 44 économies · **Historique** : 1960s+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Credit-to-GDP gaps · **Accès** : `bis` / `WS_CREDIT_GAP/Q.{CC}.P.A.C`
- **Limites** : Filtre HP sensible aux fins de séries ; faux signaux lors de rattrapages.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 5, comparabilité 5

### `credit_growth_real` — Croissance réelle du crédit privé (3 ans)  ·  priorité 4.75

- **Définition** : Variation sur 3 ans du crédit privé déflaté.
- **Interprétation** : Signal de boom de crédit (Schularick & Taylor 2012).
- **Formule** : Δ3a ln(crédit_nominal / IPC)
- **Unité** : % sur 3 ans · **Couverture** : 44 économies · **Historique** : 1960s+ · **Fréquence** : Trimestrielle
- **Source primaire** : Calcul GFIC sur BIS · **Accès** : `derived` / `private_credit_gdp, cpi`
- **Limites** : Choix de l'horizon.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 5, comparabilité 5

### `house_price_real` — Prix immobiliers résidentiels réels  ·  priorité 4.6

- **Définition** : Indice des prix du logement déflaté par l'IPC.
- **Interprétation** : Bulles immobilières : précurseur majeur des crises bancaires.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice 2010=100 · **Couverture** : ~60 pays · **Historique** : 1970+ (avancés) · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Residential property prices · **Accès** : `bis` / `WS_SPP/Q.{CC}.R.628`
- **Limites** : Méthodes nationales hétérogènes.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 5, comparabilité 4

### `dsr_private` — Ratio de service de la dette du secteur privé  ·  priorité 4.35

- **Définition** : Intérêts + amortissements / revenu.
- **Interprétation** : Pouvoir prédictif élevé à 1-2 ans (Drehmann & Juselius 2014).
- **Formule** : Série publiée telle quelle
- **Unité** : % revenu · **Couverture** : 32 économies · **Historique** : 1999+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Debt service ratios · **Accès** : `bis` / `WS_DSR/Q.{CC}.P`
- **Limites** : Hypothèses de maturité moyenne.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 3, prédictif 5, comparabilité 4

### `house_price_gap` — Écart des prix immobiliers réels à leur tendance  ·  priorité 4.35

- **Définition** : Écart en % à la tendance HP unilatérale.
- **Interprétation** : Complète le credit gap.
- **Formule** : 100 × (ln P − tendance_HP(ln P))
- **Unité** : % · **Couverture** : ~60 pays · **Historique** : 1975+ · **Fréquence** : Trimestrielle
- **Source primaire** : Calcul GFIC sur BIS · **Accès** : `derived` / `house_price_real`
- **Limites** : Sensibilité au filtre.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `price_to_income` — Prix du logement / revenu  ·  priorité 4.0

- **Définition** : Ratio prix/revenu disponible par habitant.
- **Interprétation** : Accessibilité ; mesure de surévaluation.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : OCDE · **Historique** : 1970+ · **Fréquence** : Trimestrielle
- **Source primaire** : OCDE, Analytical house prices · **Accès** : `oecd` / `DF_HOUSE_PRICES (à confirmer)`
- **Limites** : Indice, pas niveau.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 4, prédictif 4, comparabilité 4

### `price_to_rent` — Prix du logement / loyers  ·  priorité 4.0

- **Définition** : Ratio prix sur loyers.
- **Interprétation** : Rendement locatif implicite ; surévaluation.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : OCDE · **Historique** : 1970+ · **Fréquence** : Trimestrielle
- **Source primaire** : OCDE, Analytical house prices · **Accès** : `oecd` / `DF_HOUSE_PRICES (à confirmer)`
- **Limites** : Loyers réglementés dans certains pays.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 4, prédictif 4, comparabilité 4

### `cape_us` — CAPE de Shiller (S&P 500)  ·  priorité 3.9

- **Définition** : Prix / moyenne des bénéfices réels sur 10 ans.
- **Interprétation** : Prévoit mal le timing, mais assez bien les rendements à 10 ans.
- **Formule** : Série publiée telle quelle
- **Unité** : Ratio · **Couverture** : États-Unis · **Historique** : 1871+ · **Fréquence** : Mensuelle
- **Source primaire** : R. Shiller, Yale (fichier ie_data.xls) · **Accès** : `file` / `ie_data.xls`
- **Limites** : Pas d'API ; un seul pays.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 4, comparabilité 5

### `dsr_households` — Ratio de service de la dette des ménages  ·  priorité 3.75

- **Définition** : Service de la dette des ménages / revenu disponible.
- **Interprétation** : Stress des ménages face aux hausses de taux.
- **Formule** : Série publiée telle quelle
- **Unité** : % revenu · **Couverture** : 17 économies · **Historique** : 1999+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Debt service ratios · **Accès** : `bis` / `WS_DSR/Q.{CC}.H`
- **Limites** : Couverture réduite.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 3, prédictif 4, comparabilité 4

### `mcap_gdp` — Capitalisation boursière / PIB  ·  priorité 3.6

- **Définition** : Valeur des sociétés cotées domestiques en % du PIB.
- **Interprétation** : Valorisation agrégée (« ratio Buffett »).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~100 pays · **Historique** : 1975+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, WDI · **Accès** : `worldbank` / `CM.MKT.LCAP.GD.ZS`
- **Limites** : Biais des multinationales cotées.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 3

### `equity_return_3y` — Rendement réel des actions sur 3 ans  ·  priorité 3.4

- **Définition** : Performance réelle cumulée de l'indice principal.
- **Interprétation** : Euphorie de marché.
- **Formule** : Δ3a ln(indice/IPC)
- **Unité** : % · **Couverture** : ~40 pays · **Historique** : 1970+ · **Fréquence** : Mensuelle
- **Source primaire** : Calcul GFIC (indices OCDE/BIS) · **Accès** : `derived` / `share_prices_oecd, cpi`
- **Limites** : Indices de prix, hors dividendes.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 3, comparabilité 4

### `share_prices_oecd` — Indice des cours boursiers  ·  priorité 3.4

- **Définition** : Indice large des actions, OCDE.
- **Interprétation** : Brique des calculs de valorisation.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : OCDE + partenaires · **Historique** : 1960s+ · **Fréquence** : Mensuelle
- **Source primaire** : OCDE, MEI · **Accès** : `oecd` / `SPASTT01 (à confirmer)`
- **Limites** : Composition différente selon pays.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 3, comparabilité 4

### `margin_debt_us` — Dette sur marge (FINRA)  ·  priorité 3.0

- **Définition** : Encours des achats de titres à crédit.
- **Interprétation** : Levier des investisseurs particuliers.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : États-Unis · **Historique** : 1997+ · **Fréquence** : Mensuelle
- **Source primaire** : FINRA, margin statistics · **Accès** : `file` / `Fichier Excel FINRA`
- **Limites** : Pas d'API.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 3, prédictif 3, comparabilité 3

### `cre_prices` — Prix de l'immobilier commercial  ·  priorité 2.95

- **Définition** : Indice des prix de l'immobilier d'entreprise.
- **Interprétation** : Exposition bancaire et crédit privé.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : ~20 pays · **Historique** : 2000s+ · **Fréquence** : Trimestrielle
- **Source primaire** : BIS, Commercial property prices · **Accès** : `bis` / `WS_CPP (à confirmer)`
- **Limites** : Séries courtes, méthodes hétérogènes.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 2, prédictif 3, comparabilité 2

### `index_concentration` — Concentration des indices (top 10 du S&P 500)  ·  priorité 2.85

- **Définition** : Poids des 10 premières capitalisations.
- **Interprétation** : Concentration historiquement associée aux fins de rallyes étroits.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : États-Unis · **Historique** : 1980+ · **Fréquence** : Mensuelle
- **Source primaire** : S&P Dow Jones Indices · **Accès** : `paid` / `Données S&P (payantes)`
- **Limites** : Données propriétaires ; reconstitution partielle possible.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 1, prédictif 3, comparabilité 3

### `stablecoin_supply` — Offre de stablecoins  ·  priorité 2.6

- **Définition** : Capitalisation totale des stablecoins.
- **Interprétation** : Nouveau canal de run et de demande de titres courts du Trésor.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : Mondial · **Historique** : 2018+ · **Fréquence** : Quotidienne
- **Source primaire** : DefiLlama API · **Accès** : `file` / `stablecoins.llama.fi (à autoriser)`
- **Limites** : Données on-chain, méthodologie privée.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 3, disponibilité 3, prédictif 2, comparabilité 2


## 5. Richesse et inégalités de capital (19)

### `hh_net_worth_us` — Patrimoine net des ménages US  ·  priorité 3.9

- **Définition** : Actifs moins passifs des ménages (comptes financiers Z.1).
- **Interprétation** : Effet richesse et vulnérabilité aux prix d'actifs.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : États-Unis · **Historique** : 1945+ · **Fréquence** : Trimestrielle
- **Source primaire** : Fed, Financial Accounts Z.1 via FRED · **Accès** : `fred` / `TNWBSHNO`
- **Limites** : Pays unique.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 5

### `income_share_top10` — Part du revenu du top 10 %  ·  priorité 3.85

- **Définition** : Part du revenu national avant impôt.
- **Interprétation** : Répartition des fruits de la croissance.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `sptinc_p90p100_992_j`
- **Limites** : Comptes nationaux distributifs modélisés.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 4

### `income_share_bottom50` — Part du revenu des 50 % du bas  ·  priorité 3.85

- **Définition** : Part du revenu de la moitié inférieure.
- **Interprétation** : Demande de consommation des ménages à forte propension à consommer.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `sptinc_p0p50_992_j`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 4

### `labor_share` — Part du travail dans le revenu  ·  priorité 3.85

- **Définition** : Rémunération du travail (y compris indépendants) / PIB.
- **Interprétation** : Partage capital-travail ; canal clé de l'automatisation.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 2004+ · **Fréquence** : Annuelle
- **Source primaire** : OIT, indicateur ODD 10.4.1 · **Accès** : `ilo` / `LAP_2GDP_NOC_RT`
- **Limites** : Traitement des revenus mixtes modélisé.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 4

### `equity_held_top10_us` — Actions détenues par le top 10 % (US)  ·  priorité 3.85

- **Définition** : Part des actions et fonds détenus par le décile supérieur.
- **Interprétation** : Qui capte la hausse des marchés et de l'IA.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : États-Unis · **Historique** : 1989+ · **Fréquence** : Trimestrielle
- **Source primaire** : Fed, DFA · **Accès** : `file` / `dfa-corporate-equities.csv`
- **Limites** : Idem.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 4

### `wealth_share_top1` — Part de la richesse du top 1 %  ·  priorité 3.7

- **Définition** : Part de la richesse nette personnelle détenue par le 1 % le plus riche (adultes, partage égal).
- **Interprétation** : Concentration du capital ; base du modèle W(i,t).
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays + régions · **Historique** : 1995+ (monde), 1800s+ (certains pays) · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `shweal_p99p100_992_j`
- **Limites** : Fortement modélisé dans les pays sans registres fiscaux.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 3

### `wealth_share_top01` — Part de la richesse du top 0,1 %  ·  priorité 3.7

- **Définition** : Part de la richesse du 0,1 % le plus riche.
- **Interprétation** : Extrême concentration.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1995+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `shweal_p99.9p100_992_j`
- **Limites** : Incertitude élevée au sommet.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 3

### `wealth_share_top10` — Part de la richesse du top 10 %  ·  priorité 3.7

- **Définition** : Part du décile supérieur.
- **Interprétation** : Indicateur de concentration de référence.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1995+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `shweal_p90p100_992_j`
- **Limites** : Modélisé.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 3

### `wealth_share_bottom50` — Part de la richesse des 50 % du bas  ·  priorité 3.7

- **Définition** : Part de la moitié inférieure.
- **Interprétation** : Accès au capital et à l'investissement.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1995+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `shweal_p0p50_992_j`
- **Limites** : Proche de zéro, sensible aux dettes.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 3

### `income_share_top1` — Part du revenu du top 1 %  ·  priorité 3.5

- **Définition** : Part du revenu avant impôt du centile supérieur.
- **Interprétation** : Capture des gains par le sommet.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `sptinc_p99p100_992_j`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 4

### `capital_income_share` — Part du capital dans le revenu  ·  priorité 3.5

- **Définition** : Complément de la part du travail.
- **Interprétation** : Rendement capté par les détenteurs d'actifs.
- **Formule** : 1 − labor_share
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 2004+ · **Fréquence** : Annuelle
- **Source primaire** : Calcul GFIC sur OIT · **Accès** : `derived` / `labor_share`
- **Limites** : Hérite des limites OIT.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 4

### `dfa_top1_us` — Part du top 1 % dans la richesse US (DFA)  ·  priorité 3.5

- **Définition** : Comptes financiers distributifs de la Fed.
- **Interprétation** : Concentration mesurée sur comptes officiels.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : États-Unis · **Historique** : 1989+ · **Fréquence** : Trimestrielle
- **Source primaire** : Fed, Distributional Financial Accounts · **Accès** : `file` / `dfa-networth-shares.csv`
- **Limites** : Pas d'API formelle ; fichier CSV.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 4

### `wealth_income_ratio` — Ratio patrimoine national / revenu national  ·  priorité 3.25

- **Définition** : Richesse nationale nette rapportée au revenu national (β de Piketty).
- **Interprétation** : Poids du capital dans l'économie ; β élevé = rente et héritage plus importants.
- **Formule** : Série publiée telle quelle
- **Unité** : Ratio · **Couverture** : ~40 pays · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : World Inequality Database · **Accès** : `wid` / `wwealn_999_i`
- **Limites** : Valorisations de marché volatiles.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 4

### `labor_share_pwt` — Part du travail (Penn World Table)  ·  priorité 3.25

- **Définition** : Part du travail, série longue.
- **Interprétation** : Profondeur historique pour 1980+.
- **Formule** : Série publiée telle quelle
- **Unité** : Ratio · **Couverture** : ~140 pays · **Historique** : 1950-2019 · **Fréquence** : Annuelle
- **Source primaire** : Penn World Table 10.x (Groningen) · **Accès** : `file` / `pwt100.xlsx : labsh`
- **Limites** : Fin de série 2019.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 4

### `net_wealth_tax_revenue` — Recettes des impôts sur le patrimoine  ·  priorité 3.25

- **Définition** : Impôts récurrents sur la fortune nette (OCDE 4200) et successions (4300) en % du PIB.
- **Interprétation** : Terme T du modèle de richesse.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : OCDE · **Historique** : 1965+ · **Fréquence** : Annuelle
- **Source primaire** : OCDE, Revenue Statistics · **Accès** : `oecd` / `REV 4200/4300 (à confirmer)`
- **Limites** : OCDE uniquement.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 1, comparabilité 4

### `homeownership_rate` — Taux de propriétaires  ·  priorité 3.0

- **Définition** : Part des ménages propriétaires de leur logement.
- **Interprétation** : Accès au patrimoine pour les classes moyennes.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : UE + États-Unis · **Historique** : 1965+ (US), 2003+ (UE) · **Fréquence** : Annuelle
- **Source primaire** : FRED (RHORUSQ156N) ; Eurostat ilc_lvho02 · **Accès** : `fred` / `RHORUSQ156N`
- **Limites** : Définitions différentes.
- **Mise à jour** : Trimestrielle / annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 2, comparabilité 3

### `income_gini` — Gini des revenus  ·  priorité 2.95

- **Définition** : Coefficient de Gini du revenu ou de la consommation.
- **Interprétation** : Inégalité globale (0 = égalité).
- **Formule** : Série publiée telle quelle
- **Unité** : 0-100 · **Couverture** : ~170 pays · **Historique** : 1980+ (trous) · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, PIP · **Accès** : `worldbank` / `SI.POV.GINI`
- **Limites** : Enquêtes irrégulières, revenu vs consommation.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 2

### `inheritance_flow` — Flux successoral / revenu national  ·  priorité 2.2

- **Définition** : Valeur annuelle des héritages et donations.
- **Interprétation** : Poids de l'héritage dans la reproduction des inégalités.
- **Formule** : Série publiée telle quelle
- **Unité** : % revenu national · **Couverture** : ~10 pays · **Historique** : 1900+ selon pays · **Fréquence** : Annuelle
- **Source primaire** : Piketty, Alvaredo, Garbinti et al. (WID) · **Accès** : `file` / `Séries de recherche WID`
- **Limites** : Très peu de pays.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 4, disponibilité 1, prédictif 1, comparabilité 2

### `billionaire_wealth_gdp` — Fortune des milliardaires / PIB mondial  ·  priorité 2.1

- **Définition** : Richesse cumulée des milliardaires.
- **Interprétation** : Sommet de la distribution, mal capté par les enquêtes.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : Mondial · **Historique** : 1987+ · **Fréquence** : Annuelle
- **Source primaire** : Forbes (publication) · **Accès** : `paid` / `Classement Forbes`
- **Limites** : Données éditoriales, licence restrictive.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 2, prédictif 1, comparabilité 2


## 6. Technologie et productivité (15)

### `labor_productivity_growth` — Croissance de la productivité du travail  ·  priorité 4.1

- **Définition** : Variation du PIB par heure travaillée.
- **Interprétation** : Moteur de long terme des salaires et de la soutenabilité de la dette.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~190 pays (OIT), OCDE (heures) · **Historique** : 1991+ · **Fréquence** : Annuelle
- **Source primaire** : OIT, GDP per hour worked ; OCDE PDB · **Accès** : `ilo` / `GDP_2HRW_NOC_NB (à confirmer)`
- **Limites** : Heures mal mesurées hors OCDE.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 3, comparabilité 4

### `corporate_profits_gdp` — Profits des entreprises / PIB (US)  ·  priorité 3.9

- **Définition** : Profits après impôts des sociétés en % du PIB.
- **Interprétation** : Capture de la valeur par le capital.
- **Formule** : CP / GDP
- **Unité** : % PIB · **Couverture** : États-Unis · **Historique** : 1947+ · **Fréquence** : Trimestrielle
- **Source primaire** : BEA via FRED · **Accès** : `fred` / `CP / GDP`
- **Limites** : Pays unique.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 5

### `hyperscaler_capex` — Capex des hyperscalers  ·  priorité 3.7

- **Définition** : Investissements de Microsoft, Alphabet, Amazon, Meta, Oracle.
- **Interprétation** : Intensité du cycle d'investissement IA ; risque de surinvestissement.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : 5 entreprises · **Historique** : 2010+ · **Fréquence** : Trimestrielle
- **Source primaire** : SEC EDGAR (XBRL : PaymentsToAcquirePropertyPlantAndEquipment) · **Accès** : `file` / `sec.gov API (à autoriser)`
- **Limites** : Inclut des investissements non IA.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 3, prédictif 3, comparabilité 3

### `rd_gdp` — Dépenses de R&D / PIB  ·  priorité 3.5

- **Définition** : Dépenses intérieures brutes de R&D.
- **Interprétation** : Capacité d'innovation future.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~120 pays · **Historique** : 1996+ · **Fréquence** : Annuelle
- **Source primaire** : UNESCO via Banque mondiale · **Accès** : `worldbank` / `GB.XPD.RSDV.GD.ZS`
- **Limites** : Délais de publication de 2-3 ans.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 4

### `tfp_growth` — Croissance de la productivité globale des facteurs  ·  priorité 3.45

- **Définition** : Résidu de croissance non expliqué par capital et travail.
- **Interprétation** : Mesure de l'efficacité ; canal principal du scénario IA.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~120 pays · **Historique** : 1954-2019 · **Fréquence** : Annuelle
- **Source primaire** : Penn World Table (rtfpna) · **Accès** : `file` / `pwt100.xlsx : rtfpna`
- **Limites** : Résidu ; fin de série 2019 (compléter avec Conference Board).
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 5, disponibilité 3, prédictif 2, comparabilité 3

### `internet_users` — Utilisateurs d'Internet  ·  priorité 3.15

- **Définition** : Part de la population utilisant Internet.
- **Interprétation** : Pré-condition de diffusion de l'IA.
- **Formule** : Série publiée telle quelle
- **Unité** : % population · **Couverture** : ~200 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : UIT via Banque mondiale · **Accès** : `worldbank` / `IT.NET.USER.ZS`
- **Limites** : Estimations UIT.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 5, prédictif 1, comparabilité 4

### `ai_private_investment` — Investissement privé dans l'IA  ·  priorité 2.95

- **Définition** : Financements privés dans les entreprises d'IA.
- **Interprétation** : Vague d'adoption et risque de bulle.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : ~30 pays · **Historique** : 2013+ · **Fréquence** : Annuelle
- **Source primaire** : Stanford AI Index · **Accès** : `file` / `AI Index (données publiques)`
- **Limites** : Données de tiers (Quid), changements de méthode.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 2

### `robot_density` — Densité de robots industriels  ·  priorité 2.85

- **Définition** : Robots pour 10 000 salariés de l'industrie.
- **Interprétation** : Exposition à l'automatisation physique.
- **Formule** : Série publiée telle quelle
- **Unité** : Robots / 10 000 · **Couverture** : ~40 pays · **Historique** : 1993+ · **Fréquence** : Annuelle
- **Source primaire** : IFR, World Robotics · **Accès** : `paid` / `Rapport IFR (payant)`
- **Limites** : Licence ; seules les données publiées en communiqué sont utilisables.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 2, prédictif 2, comparabilité 3

### `ict_investment_share` — Investissement TIC / investissement total  ·  priorité 2.85

- **Définition** : Part des équipements TIC et logiciels dans la FBCF.
- **Interprétation** : Intensité numérique du capital.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : OCDE · **Historique** : 1995+ · **Fréquence** : Annuelle
- **Source primaire** : OCDE, comptes nationaux · **Accès** : `oecd` / `SNA_TABLE (à confirmer)`
- **Limites** : OCDE uniquement.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 1, comparabilité 3

### `genai_exposure` — Exposition des emplois à l'IA générative  ·  priorité 2.8

- **Définition** : Part de l'emploi dans des tâches exposées à l'IA générative.
- **Interprétation** : Exposition ≠ destruction : mesure un potentiel d'automatisation ou d'augmentation.
- **Formule** : Série publiée telle quelle
- **Unité** : % emploi · **Couverture** : ~60 pays · **Historique** : Ponctuel (2023, 2025) · **Fréquence** : Annuelle
- **Source primaire** : OIT (Gmyrek et al.) ; FMI (Cazzaniga et al. 2024) · **Accès** : `file` / `Annexes des études`
- **Limites** : Indicateur ponctuel, méthodologie fondée sur les tâches.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 5, disponibilité 2, prédictif 1, comparabilité 2

### `semiconductor_sales` — Ventes mondiales de semi-conducteurs  ·  priorité 2.75

- **Définition** : Chiffre d'affaires mondial des semi-conducteurs.
- **Interprétation** : Cycle technologique et dépendance géographique.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : Mondial · **Historique** : 1986+ · **Fréquence** : Mensuelle
- **Source primaire** : WSTS / SIA · **Accès** : `file` / `Communiqués SIA`
- **Limites** : Données détaillées payantes.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 3, prédictif 2, comparabilité 3

### `high_tech_exports` — Exportations de haute technologie  ·  priorité 2.75

- **Définition** : Part des produits manufacturés de haute technologie dans les exportations.
- **Interprétation** : Positionnement technologique.
- **Formule** : Série publiée telle quelle
- **Unité** : % exportations manuf. · **Couverture** : ~180 pays · **Historique** : 2007+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale (Comtrade) · **Accès** : `worldbank` / `TX.VAL.TECH.MF.ZS`
- **Limites** : Biais d'assemblage (valeur brute, pas ajoutée).
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 1, comparabilité 3

### `patents_residents` — Brevets déposés par des résidents  ·  priorité 2.75

- **Définition** : Demandes de brevets par des résidents.
- **Interprétation** : Production d'innovation.
- **Formule** : Série publiée telle quelle
- **Unité** : Nombre · **Couverture** : ~150 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : OMPI via Banque mondiale · **Accès** : `worldbank` / `IP.PAT.RESD`
- **Limites** : Qualité très variable des brevets.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 1, comparabilité 3

### `datacenter_electricity` — Consommation électrique des data centers  ·  priorité 2.45

- **Définition** : Électricité consommée par les centres de données.
- **Interprétation** : Contrainte énergétique de l'IA.
- **Formule** : Série publiée telle quelle
- **Unité** : TWh · **Couverture** : Mondial + régions · **Historique** : 2015+ · **Fréquence** : Annuelle
- **Source primaire** : AIE, Energy and AI · **Accès** : `file` / `Rapport AIE`
- **Limites** : Estimations modélisées.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 2, prédictif 1, comparabilité 2

### `tech_market_concentration` — Concentration des marchés technologiques  ·  priorité 2.2

- **Définition** : Part de marché des 4 premiers acteurs (cloud, puces, IA).
- **Interprétation** : Rentes et risque systémique de dépendance.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : Mondial · **Historique** : 2015+ · **Fréquence** : Annuelle
- **Source primaire** : Synergy, TrendForce (données publiées) · **Accès** : `paid` / `Rapports sectoriels`
- **Limites** : Données propriétaires.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 1, prédictif 1, comparabilité 2


## 7. Travail et démographie (13)

### `unemployment_rate` — Taux de chômage  ·  priorité 4.35

- **Définition** : Chômeurs / population active (estimation modélisée OIT).
- **Interprétation** : Cycle et canal de déplacement technologique.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1991+ · **Fréquence** : Annuelle
- **Source primaire** : OIT via Banque mondiale · **Accès** : `worldbank` / `SL.UEM.TOTL.ZS`
- **Limites** : Estimations modélisées pour beaucoup de pays.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 4

### `old_age_dependency` — Ratio de dépendance des personnes âgées  ·  priorité 4.25

- **Définition** : 65 ans et plus / 15-64 ans.
- **Interprétation** : Pression sur retraites, santé et épargne.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~200 pays · **Historique** : 1960+ ; projections ONU à 2100 · **Fréquence** : Annuelle
- **Source primaire** : ONU, World Population Prospects · **Accès** : `worldbank` / `SP.POP.DPND.OL`
- **Limites** : Projections sensibles à la fécondité.
- **Mise à jour** : Biennale (WPP)
- **Notes** : pertinence 5, disponibilité 5, prédictif 2, comparabilité 5

### `working_age_growth` — Croissance de la population en âge de travailler  ·  priorité 4.0

- **Définition** : Variation de la population 15-64 ans.
- **Interprétation** : Contribution démographique à la croissance potentielle.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~200 pays · **Historique** : 1950-2100 · **Fréquence** : Annuelle
- **Source primaire** : ONU, World Population Prospects · **Accès** : `un_wpp` / `WPP2024 (à confirmer)`
- **Limites** : Projections.
- **Mise à jour** : Biennale
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 5

### `employment_ratio` — Taux d'emploi  ·  priorité 3.75

- **Définition** : Emploi / population de 15 ans et plus.
- **Interprétation** : Mesure moins sensible aux sorties d'activité.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1991+ · **Fréquence** : Annuelle
- **Source primaire** : OIT via Banque mondiale · **Accès** : `worldbank` / `SL.EMP.TOTL.SP.ZS`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 4

### `youth_unemployment` — Chômage des jeunes  ·  priorité 3.75

- **Définition** : Chômage des 15-24 ans.
- **Interprétation** : Risque social et politique.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1991+ · **Fréquence** : Annuelle
- **Source primaire** : OIT via Banque mondiale · **Accès** : `worldbank` / `SL.UEM.1524.ZS`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 4

### `population_total` — Population totale  ·  priorité 3.65

- **Définition** : Population résidente.
- **Interprétation** : Dénominateur des grandeurs par habitant.
- **Formule** : Série publiée telle quelle
- **Unité** : Personnes · **Couverture** : ~200 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : ONU via Banque mondiale · **Accès** : `worldbank` / `SP.POP.TOTL`
- **Limites** : Recensements irréguliers.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 1, comparabilité 5

### `fertility_rate` — Indice de fécondité  ·  priorité 3.65

- **Définition** : Naissances par femme.
- **Interprétation** : Trajectoire démographique de long terme.
- **Formule** : Série publiée telle quelle
- **Unité** : Naissances/femme · **Couverture** : ~200 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : ONU via Banque mondiale · **Accès** : `worldbank` / `SP.DYN.TFRT.IN`
- **Limites** : Estimations.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 1, comparabilité 5

### `life_expectancy` — Espérance de vie  ·  priorité 3.3

- **Définition** : Espérance de vie à la naissance.
- **Interprétation** : Durée des retraites, épargne de cycle de vie.
- **Formule** : Série publiée telle quelle
- **Unité** : Années · **Couverture** : ~200 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : ONU via Banque mondiale · **Accès** : `worldbank` / `SP.DYN.LE00.IN`
- **Limites** : Estimations.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 5, prédictif 1, comparabilité 5

### `health_spending_gdp` — Dépenses de santé / PIB  ·  priorité 3.15

- **Définition** : Dépense courante de santé.
- **Interprétation** : Pression budgétaire du vieillissement.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 2000+ · **Fréquence** : Annuelle
- **Source primaire** : OMS via Banque mondiale · **Accès** : `worldbank` / `SH.XPD.CHEX.GD.ZS`
- **Limites** : Délais de publication.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 5, prédictif 1, comparabilité 4

### `net_migration` — Migration nette  ·  priorité 3.15

- **Définition** : Immigrés moins émigrés.
- **Interprétation** : Ajustement démographique des pays vieillissants.
- **Formule** : Série publiée telle quelle
- **Unité** : Personnes · **Couverture** : ~200 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : ONU via Banque mondiale · **Accès** : `worldbank` / `SM.POP.NETM`
- **Limites** : Estimations résiduelles.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 5, prédictif 1, comparabilité 4

### `real_wage_growth` — Croissance des salaires réels  ·  priorité 3.1

- **Définition** : Variation des salaires réels moyens.
- **Interprétation** : Partage des gains de productivité.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~130 pays · **Historique** : 2006+ · **Fréquence** : Annuelle
- **Source primaire** : OIT, Global Wage Report · **Accès** : `ilo` / `Base OIT (à confirmer)`
- **Limites** : Couverture irrégulière.
- **Mise à jour** : Biennale
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 3

### `pension_spending_gdp` — Dépenses publiques de retraite / PIB  ·  priorité 3.0

- **Définition** : Prestations vieillesse et survivants.
- **Interprétation** : Choc démographique sur les finances publiques.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : OCDE · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : OCDE, SOCX · **Accès** : `oecd` / `SOCX_AGG (à confirmer)`
- **Limites** : OCDE uniquement.
- **Mise à jour** : Biennale
- **Notes** : pertinence 4, disponibilité 3, prédictif 1, comparabilité 4

### `informal_employment` — Emploi informel  ·  priorité 2.1

- **Définition** : Part de l'emploi informel.
- **Interprétation** : Base fiscale étroite et vulnérabilité sociale.
- **Formule** : Série publiée telle quelle
- **Unité** : % emploi · **Couverture** : ~100 pays · **Historique** : 2000+ (trous) · **Fréquence** : Annuelle
- **Source primaire** : OIT · **Accès** : `ilo` / `EMP_NIFL (à confirmer)`
- **Limites** : Enquêtes irrégulières.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 3, disponibilité 2, prédictif 1, comparabilité 2


## 8. Géopolitique et commerce (13)

### `usd_reserve_share` — Part du dollar dans les réserves de change  ·  priorité 3.85

- **Définition** : Réserves allouées en USD / réserves allouées totales.
- **Interprétation** : Diversification monétaire, dédollarisation.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : Mondial · **Historique** : 1999+ · **Fréquence** : Trimestrielle
- **Source primaire** : FMI, COFER · **Accès** : `imf_sdmx` / `COFER (à confirmer)`
- **Limites** : Composition non allouée pour certains pays.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 5, disponibilité 4, prédictif 2, comparabilité 4

### `trade_openness` — Ouverture commerciale  ·  priorité 3.75

- **Définition** : Exportations + importations / PIB.
- **Interprétation** : Exposition à la fragmentation du commerce.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~200 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, WDI · **Accès** : `worldbank` / `NE.TRD.GNFS.ZS`
- **Limites** : Biais des petits pays et réexportations.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 4

### `gpr_index` — Indice de risque géopolitique (GPR)  ·  priorité 3.75

- **Définition** : Fréquence d'articles de presse sur les tensions géopolitiques.
- **Interprétation** : Chocs géopolitiques et investissement.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice (1985-2019 = 100) · **Couverture** : Monde + 44 pays · **Historique** : 1900+ (historique), 1985+ · **Fréquence** : Mensuelle
- **Source primaire** : Caldara & Iacoviello (2022) · **Accès** : `file` / `data_gpr_export.xls`
- **Limites** : Mesure médiatique (biais anglophone).
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 4

### `military_spending_gdp` — Dépenses militaires / PIB  ·  priorité 3.75

- **Définition** : Dépenses de défense.
- **Interprétation** : Réarmement, pression budgétaire et risque de conflit.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~170 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : SIPRI via Banque mondiale · **Accès** : `worldbank` / `MS.MIL.XPND.GD.ZS`
- **Limites** : Opacité de certains pays.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 4

### `fdi_inflows_gdp` — IDE entrants / PIB  ·  priorité 3.6

- **Définition** : Investissements directs étrangers nets entrants.
- **Interprétation** : Attractivité et relocalisations (friend-shoring).
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~200 pays · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : FMI BOP via Banque mondiale · **Accès** : `worldbank` / `BX.KLT.DINV.WD.GD.ZS`
- **Limites** : Flux de transit (paradis fiscaux).
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 2, comparabilité 3

### `epu_index` — Incertitude de politique économique (EPU)  ·  priorité 3.4

- **Définition** : Indice textuel d'incertitude économique.
- **Interprétation** : Report des investissements.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice · **Couverture** : ~25 pays + monde · **Historique** : 1985+ · **Fréquence** : Mensuelle
- **Source primaire** : Baker, Bloom & Davis · **Accès** : `file` / `policyuncertainty.com (fichiers)`
- **Limites** : Mesure médiatique.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 3, comparabilité 4

### `tariff_weighted` — Droits de douane moyens pondérés  ·  priorité 3.35

- **Définition** : Taux moyen appliqué, pondéré par les échanges.
- **Interprétation** : Protectionnisme.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~170 pays · **Historique** : 1988+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale (WITS/TRAINS) · **Accès** : `worldbank` / `TM.TAX.MRCH.WM.AR.ZS`
- **Limites** : Retards et changements de nomenclature ; mal adapté aux hausses de 2025.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 3

### `supply_chain_pressure` — Pression sur les chaînes d'approvisionnement (GSCPI)  ·  priorité 3.25

- **Définition** : Indice composite de la Fed de New York.
- **Interprétation** : Chocs d'offre et inflation importée.
- **Formule** : Série publiée telle quelle
- **Unité** : Écart-type · **Couverture** : Mondial · **Historique** : 1997+ · **Fréquence** : Mensuelle
- **Source primaire** : Fed de New York · **Accès** : `file` / `gscpi_data.xlsx`
- **Limites** : Pas d'API.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 3, comparabilité 3

### `trade_interventions` — Interventions commerciales nuisibles  ·  priorité 3.1

- **Définition** : Nombre de mesures discriminatoires recensées.
- **Interprétation** : Fragmentation en temps réel.
- **Formule** : Série publiée telle quelle
- **Unité** : Nombre · **Couverture** : Mondial · **Historique** : 2008+ · **Fréquence** : Quotidienne
- **Source primaire** : Global Trade Alert · **Accès** : `file` / `API GTA (clé requise)`
- **Limites** : Comptage, pas intensité.
- **Mise à jour** : Continue
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 3

### `cb_gold_share` — Or dans les réserves des banques centrales  ·  priorité 3.1

- **Définition** : Part de l'or dans les réserves totales.
- **Interprétation** : Défiance envers les actifs de réserve exposés aux sanctions.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~100 pays · **Historique** : 2000+ · **Fréquence** : Trimestrielle
- **Source primaire** : FMI IFS ; World Gold Council · **Accès** : `imf_sdmx` / `IFS (à confirmer)`
- **Limites** : Valorisation au prix de marché.
- **Mise à jour** : Trimestrielle
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 3

### `sanctions_active` — Sanctions actives  ·  priorité 2.85

- **Définition** : Nombre de régimes de sanctions en vigueur par pays.
- **Interprétation** : Exposition aux gels d'actifs et à la fragmentation.
- **Formule** : Série publiée telle quelle
- **Unité** : Nombre · **Couverture** : Mondial · **Historique** : 1950-2023 · **Fréquence** : Annuelle
- **Source primaire** : Global Sanctions Database (Felbermayr et al.) · **Accès** : `file` / `GSDB (sur demande)`
- **Limites** : Mise à jour irrégulière.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 4, disponibilité 2, prédictif 2, comparabilité 3

### `capital_controls` — Indice de contrôles des capitaux  ·  priorité 2.5

- **Définition** : Restrictions sur les flux de capitaux (entrées/sorties).
- **Interprétation** : Fragmentation financière.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice 0-1 · **Couverture** : ~100 pays · **Historique** : 1995-2021 · **Fréquence** : Annuelle
- **Source primaire** : Fernández, Klein, Rebucci, Schindler & Uribe · **Accès** : `file` / `Fichier des auteurs`
- **Limites** : Mise à jour irrégulière.
- **Mise à jour** : Irrégulière
- **Notes** : pertinence 3, disponibilité 2, prédictif 2, comparabilité 3

### `swf_assets` — Actifs des fonds souverains  ·  priorité 2.1

- **Définition** : Actifs sous gestion des fonds souverains.
- **Interprétation** : Puissance financière des États pétroliers et asiatiques.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : ~100 fonds · **Historique** : 2007+ · **Fréquence** : Annuelle
- **Source primaire** : IFSWF / SWF Institute · **Accès** : `paid` / `Rapports (partiellement payants)`
- **Limites** : Opacité.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 2, prédictif 1, comparabilité 2


## 9. Énergie et ressources naturelles (14)

### `brent_price` — Prix du Brent  ·  priorité 4.5

- **Définition** : Prix spot du pétrole Brent.
- **Interprétation** : Choc d'offre majeur : inflation, termes de l'échange, géopolitique.
- **Formule** : Série publiée telle quelle
- **Unité** : USD/baril · **Couverture** : Mondial · **Historique** : 1987+ · **Fréquence** : Quotidienne
- **Source primaire** : EIA via FRED · **Accès** : `fred` / `DCOILBRENTEU`
- **Limites** : —
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 5

### `commodity_index` — Indice des prix des matières premières (FMI)  ·  priorité 3.75

- **Définition** : Indice composite PCPS.
- **Interprétation** : Cycle des matières premières et pays exportateurs.
- **Formule** : Série publiée telle quelle
- **Unité** : Indice 2016=100 · **Couverture** : Mondial · **Historique** : 1992+ · **Fréquence** : Mensuelle
- **Source primaire** : FMI, Primary Commodity Prices · **Accès** : `imf_sdmx` / `PCPS/M.W00.PALLFNF.IX (à confirmer)`
- **Limites** : Pondérations fixes.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 4

### `natgas_eu` — Prix du gaz en Europe  ·  priorité 3.75

- **Définition** : Prix du gaz naturel européen.
- **Interprétation** : Choc énergétique européen (2022).
- **Formule** : Série publiée telle quelle
- **Unité** : USD/MMBtu · **Couverture** : Europe · **Historique** : 1960+ (mensuel) · **Fréquence** : Mensuelle
- **Source primaire** : Banque mondiale, Pink Sheet · **Accès** : `file` / `CMO-Historical-Data-Monthly.xlsx`
- **Limites** : Pas d'API ; fichier mensuel.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 3, comparabilité 4

### `gold_price` — Prix de l'or  ·  priorité 3.65

- **Définition** : Prix de l'once d'or.
- **Interprétation** : Valeur refuge, dédollarisation.
- **Formule** : Série publiée telle quelle
- **Unité** : USD/once · **Couverture** : Mondial · **Historique** : 1960+ · **Fréquence** : Mensuelle
- **Source primaire** : Banque mondiale, Pink Sheet · **Accès** : `file` / `CMO-Historical-Data-Monthly.xlsx`
- **Limites** : Moyenne mensuelle.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 5

### `wti_price` — Prix du WTI  ·  priorité 3.55

- **Définition** : Prix spot du pétrole WTI.
- **Interprétation** : Référence américaine.
- **Formule** : Série publiée telle quelle
- **Unité** : USD/baril · **Couverture** : États-Unis · **Historique** : 1986+ · **Fréquence** : Quotidienne
- **Source primaire** : EIA via FRED · **Accès** : `fred` / `DCOILWTICO`
- **Limites** : Écarts de logistique (Cushing).
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 3, disponibilité 5, prédictif 2, comparabilité 5

### `oil_rents_gdp` — Rentes pétrolières / PIB  ·  priorité 3.5

- **Définition** : Valeur de la production pétrolière moins coûts.
- **Interprétation** : Dépendance aux hydrocarbures des pays du Golfe.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale · **Accès** : `worldbank` / `NY.GDP.PETR.RT.ZS`
- **Limites** : Coûts estimés.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 2, comparabilité 4

### `energy_import_dependency` — Dépendance énergétique  ·  priorité 3.25

- **Définition** : Importations nettes d'énergie / consommation.
- **Interprétation** : Vulnérabilité aux chocs de prix.
- **Formule** : Série publiée telle quelle
- **Unité** : % consommation · **Couverture** : ~170 pays · **Historique** : 1960-2015+ · **Fréquence** : Annuelle
- **Source primaire** : AIE via Banque mondiale · **Accès** : `worldbank` / `EG.IMP.CONS.ZS`
- **Limites** : Série interrompue pour certains pays.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 2, comparabilité 4

### `resource_rents_gdp` — Rentes des ressources naturelles / PIB  ·  priorité 3.15

- **Définition** : Somme des rentes (pétrole, gaz, minerais, forêts).
- **Interprétation** : Exposition aux cycles des matières premières.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale · **Accès** : `worldbank` / `NY.GDP.TOTL.RT.ZS`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 2, comparabilité 4

### `co2_per_gdp` — Émissions de CO₂ / PIB  ·  priorité 3.15

- **Définition** : Intensité carbone de l'économie.
- **Interprétation** : Exposition au risque de transition.
- **Formule** : Série publiée telle quelle
- **Unité** : kg / USD PPA · **Couverture** : ~200 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : Global Carbon Project via OWID (GitHub) · **Accès** : `github_owid` / `owid/co2-data : co2_per_gdp`
- **Limites** : Données retraitées par OWID.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 5, prédictif 1, comparabilité 4

### `energy_intensity` — Intensité énergétique  ·  priorité 2.9

- **Définition** : Énergie primaire / PIB (PPA).
- **Interprétation** : Sensibilité économique aux prix de l'énergie.
- **Formule** : Série publiée telle quelle
- **Unité** : MJ / USD PPA · **Couverture** : ~190 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, SE4ALL · **Accès** : `worldbank` / `EG.EGY.PRIM.PP.KD`
- **Limites** : Délais.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 1, comparabilité 4

### `renewable_share` — Part des renouvelables  ·  priorité 2.9

- **Définition** : Énergies renouvelables / consommation finale.
- **Interprétation** : Avancement de la transition.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1990+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, SE4ALL · **Accès** : `worldbank` / `EG.FEC.RNEW.ZS`
- **Limites** : Inclut la biomasse traditionnelle.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 3, disponibilité 4, prédictif 1, comparabilité 4

### `climate_losses` — Pertes économiques des catastrophes naturelles  ·  priorité 2.85

- **Définition** : Pertes totales et assurées liées aux événements climatiques.
- **Interprétation** : Risque physique et assurabilité.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD · **Couverture** : Mondial · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : EM-DAT (UCLouvain) ; Munich Re · **Accès** : `file` / `EM-DAT (inscription)`
- **Limites** : Sous-déclaration des pertes non assurées.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 1, comparabilité 3

### `eu_carbon_price` — Prix du carbone (EU ETS)  ·  priorité 2.5

- **Définition** : Prix du quota d'émission européen.
- **Interprétation** : Coût de la transition, recettes publiques.
- **Formule** : Série publiée telle quelle
- **Unité** : EUR/tCO₂ · **Couverture** : UE · **Historique** : 2005+ · **Fréquence** : Quotidienne
- **Source primaire** : ICAP / Ember · **Accès** : `file` / `Fichiers ICAP`
- **Limites** : Pas d'API officielle libre.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 3, disponibilité 3, prédictif 1, comparabilité 3

### `critical_minerals_hhi` — Concentration du raffinage des minerais critiques  ·  priorité 2.45

- **Définition** : Part du premier pays dans le raffinage (lithium, cobalt, terres rares).
- **Interprétation** : Dépendance stratégique (Chine).
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : Mondial · **Historique** : 2020+ · **Fréquence** : Annuelle
- **Source primaire** : AIE, Global Critical Minerals Outlook · **Accès** : `file` / `Annexes AIE`
- **Limites** : Séries courtes.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 2, prédictif 1, comparabilité 2


## 10. Vulnérabilités souveraines et externes (19)

### `current_account_gdp` — Solde courant / PIB  ·  priorité 4.6

- **Définition** : Balance des transactions courantes.
- **Interprétation** : Déficits persistants = dépendance aux financements étrangers.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~190 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `BCA_NGDPD`
- **Limites** : Asymétries mondiales.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 5, prédictif 4, comparabilité 4

### `st_debt_reserves` — Dette extérieure à court terme / réserves  ·  priorité 4.6

- **Définition** : Dette à moins d'un an / réserves de change.
- **Interprétation** : Règle de Greenspan-Guidotti : > 100 % = vulnérable.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~120 PRFI · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, IDS · **Accès** : `worldbank` / `DT.DOD.DSTC.IR.ZS`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 5, comparabilité 4

### `reserves_gdp` — Réserves / PIB  ·  priorité 4.5

- **Définition** : Réserves de change (hors or) en % du PIB.
- **Interprétation** : Autoassurance ; prédicteur des crises de change (Frankel & Saravelos 2012).
- **Formule** : réserves_hors_or / PIB_nominal_USD
- **Unité** : % PIB · **Couverture** : ~170 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : FMI IFS / Banque mondiale · **Accès** : `worldbank` / `FI.RES.XGLD.CD / NY.GDP.MKTP.CD`
- **Limites** : Valorisation en USD.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 5, comparabilité 4

### `external_debt_gni` — Dette extérieure / RNB  ·  priorité 4.35

- **Définition** : Dette extérieure totale (publique et privée).
- **Interprétation** : Solvabilité externe des pays émergents.
- **Formule** : Série publiée telle quelle
- **Unité** : % RNB · **Couverture** : ~120 PRFI · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, International Debt Statistics · **Accès** : `worldbank` / `DT.DOD.DECT.GN.ZS`
- **Limites** : Pays à revenu faible et intermédiaire uniquement.
- **Mise à jour** : Annuelle (décembre)
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `debt_service_exports` — Service de la dette extérieure / exportations  ·  priorité 4.35

- **Définition** : Paiements d'intérêts et de principal / exportations.
- **Interprétation** : Capacité de paiement en devises.
- **Formule** : Série publiée telle quelle
- **Unité** : % exportations · **Couverture** : ~120 PRFI · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale, IDS · **Accès** : `worldbank` / `DT.TDS.DECT.EX.ZS`
- **Limites** : Idem.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 4, prédictif 4, comparabilité 4

### `sovereign_default` — Défaut souverain (Banque du Canada / Banque d'Angleterre)  ·  priorité 4.35

- **Définition** : Montants en défaut par créancier.
- **Interprétation** : Variable cible des crises de dette souveraine.
- **Formule** : Série publiée telle quelle
- **Unité** : Md USD / 0-1 · **Couverture** : ~150 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : BoC-BoE Sovereign Default Database · **Accès** : `file` / `Fichier Excel BoC`
- **Limites** : Mise à jour annuelle.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 5, disponibilité 3, prédictif 5, comparabilité 4

### `nominal_gdp_growth` — Croissance du PIB nominal  ·  priorité 4.35

- **Définition** : Variation annuelle du PIB en monnaie nationale.
- **Interprétation** : Terme g de l'identité de la dette.
- **Formule** : 100 × (PIB_nominal(t)/PIB_nominal(t−1) − 1)
- **Unité** : % a/a · **Couverture** : ~190 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `NGDP (calcul) / NGDP_RPCH + PCPIPCH`
- **Limites** : Révisions.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 4

### `real_gdp_growth` — Croissance du PIB réel  ·  priorité 4.35

- **Définition** : Variation annuelle du PIB en volume.
- **Interprétation** : Cycle et dénominateur de tous les ratios.
- **Formule** : Série publiée telle quelle
- **Unité** : % a/a · **Couverture** : ~190 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `NGDP_RPCH`
- **Limites** : Révisions importantes.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 5, prédictif 3, comparabilité 4

### `reserves_months_imports` — Réserves en mois d'importations  ·  priorité 4.25

- **Définition** : Réserves totales / importations mensuelles.
- **Interprétation** : Coussin de liquidité externe.
- **Formule** : Série publiée telle quelle
- **Unité** : Mois · **Couverture** : ~170 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale · **Accès** : `worldbank` / `FI.RES.TOTL.MO`
- **Limites** : Ne tient pas compte des dettes.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 4, comparabilité 4

### `reer_gap` — Écart du taux de change effectif réel  ·  priorité 4.0

- **Définition** : Écart du TCER à sa moyenne sur 10 ans.
- **Interprétation** : Surévaluation → crises de change.
- **Formule** : 100 × (TCER / moyenne_10a − 1)
- **Unité** : % · **Couverture** : ~60 pays · **Historique** : 1994+ · **Fréquence** : Mensuelle
- **Source primaire** : BIS, Effective exchange rates · **Accès** : `bis` / `WS_EER/M.R.B.{CC}`
- **Limites** : Choix de la référence.
- **Mise à jour** : Mensuelle
- **Notes** : pertinence 4, disponibilité 4, prédictif 4, comparabilité 4

### `fx_depreciation` — Dépréciation annuelle de la monnaie  ·  priorité 4.0

- **Définition** : Variation annuelle du taux de change contre USD.
- **Interprétation** : Définition des crises de change (L&V : ≥ 30 %).
- **Formule** : 100 × (e(t)/e(t−1) − 1)
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1960+ · **Fréquence** : Annuelle
- **Source primaire** : Banque mondiale / FMI · **Accès** : `worldbank` / `PA.NUS.FCRF`
- **Limites** : Taux officiels parfois fictifs (marchés parallèles).
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 5, prédictif 3, comparabilité 4

### `gdp_share_world_ppp` — Part du PIB mondial (PPA)  ·  priorité 3.85

- **Définition** : PIB national / PIB mondial en PPA.
- **Interprétation** : Déplacement du centre de gravité économique.
- **Formule** : Série publiée telle quelle
- **Unité** : % · **Couverture** : ~190 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `PPPSH`
- **Limites** : Révisions PPA.
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 5, disponibilité 5, prédictif 1, comparabilité 4

### `gross_financing_needs` — Besoin de financement brut de l'État  ·  priorité 3.7

- **Définition** : Déficit + dette arrivant à échéance dans l'année.
- **Interprétation** : Risque de refinancement : > 15 % du PIB (émergents) ou > 20 % (avancés) selon le FMI.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~80 pays · **Historique** : 2010+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, Fiscal Monitor · **Accès** : `file` / `Tableaux statistiques du Fiscal Monitor`
- **Limites** : Pas d'API.
- **Mise à jour** : Semestrielle
- **Notes** : pertinence 5, disponibilité 2, prédictif 4, comparabilité 3

### `niip_gdp` — Position extérieure nette / PIB  ·  priorité 3.5

- **Définition** : Actifs moins passifs extérieurs.
- **Interprétation** : Dépendance structurelle aux capitaux étrangers.
- **Formule** : Série publiée telle quelle
- **Unité** : % PIB · **Couverture** : ~170 pays · **Historique** : 1970+ · **Fréquence** : Annuelle
- **Source primaire** : Lane & Milesi-Ferretti, External Wealth of Nations ; FMI IIP · **Accès** : `file` / `EWN dataset`
- **Limites** : Valorisations hétérogènes.
- **Mise à jour** : Annuelle
- **Notes** : pertinence 4, disponibilité 3, prédictif 3, comparabilité 4

### `gdp_per_capita_ppp` — PIB par habitant (PPA)  ·  priorité 3.5

- **Définition** : PIB par habitant en dollars internationaux.
- **Interprétation** : Niveau de vie et convergence.
- **Formule** : Série publiée telle quelle
- **Unité** : USD PPA · **Couverture** : ~190 pays · **Historique** : 1980+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, WEO · **Accès** : `imf_datamapper` / `PPPPC`
- **Limites** : Révisions des PPA (ICP).
- **Mise à jour** : Avril / octobre
- **Notes** : pertinence 4, disponibilité 5, prédictif 1, comparabilité 4

### `imf_program` — Programme FMI en cours  ·  priorité 3.15

- **Définition** : Présence d'un accord de financement FMI.
- **Interprétation** : Marqueur de détresse financière externe.
- **Formule** : Série publiée telle quelle
- **Unité** : 0/1 · **Couverture** : ~190 pays · **Historique** : 1952+ · **Fréquence** : Annuelle
- **Source primaire** : FMI, MONA ; Lending arrangements · **Accès** : `file` / `MONA database`
- **Limites** : Indicateur de réponse, pas de vulnérabilité.
- **Mise à jour** : Continue
- **Notes** : pertinence 3, disponibilité 4, prédictif 2, comparabilité 4

### `sovereign_cds` — CDS souverain à 5 ans  ·  priorité 3.1

- **Définition** : Prime d'assurance contre le défaut.
- **Interprétation** : Signal de marché le plus rapide.
- **Formule** : Série publiée telle quelle
- **Unité** : points de base · **Couverture** : ~70 pays · **Historique** : 2004+ · **Fréquence** : Quotidienne
- **Source primaire** : Fournisseurs de marché · **Accès** : `paid` / `Bloomberg / LSEG (payant)`
- **Limites** : Payant ; liquidité faible pour certains pays.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 1, prédictif 4, comparabilité 3

### `embi_spread` — Spread souverain émergent (EMBI)  ·  priorité 3.1

- **Définition** : Écart des obligations souveraines en USD.
- **Interprétation** : Accès au marché des émergents.
- **Formule** : Série publiée telle quelle
- **Unité** : points de base · **Couverture** : ~70 pays · **Historique** : 1993+ · **Fréquence** : Quotidienne
- **Source primaire** : J.P. Morgan · **Accès** : `paid` / `EMBI (licence)`
- **Limites** : Payant.
- **Mise à jour** : Quotidienne
- **Notes** : pertinence 4, disponibilité 1, prédictif 4, comparabilité 3

### `sovereign_rating` — Note souveraine  ·  priorité 2.25

- **Définition** : Note de crédit à long terme en devises.
- **Interprétation** : Coût d'emprunt et éligibilité des investisseurs.
- **Formule** : Série publiée telle quelle
- **Unité** : Échelle numérique · **Couverture** : ~140 pays · **Historique** : 1980+ · **Fréquence** : Événementielle
- **Source primaire** : S&P, Moody's, Fitch · **Accès** : `paid` / `Données des agences (licence)`
- **Limites** : Licence restrictive ; notes procycliques.
- **Mise à jour** : Continue
- **Notes** : pertinence 3, disponibilité 1, prédictif 2, comparabilité 3
