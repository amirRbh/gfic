"""Catalogue des indicateurs macro-financiers du GFIC.

Génère research/indicators.yaml et docs/02_catalogue_indicateurs.md.
Chaque indicateur porte 4 notes (1-5) qui fixent sa priorité :
  rel  = pertinence pour les 5 questions du GFIC
  av   = disponibilité (couverture pays x profondeur historique x accès libre)
  pred = valeur prédictive documentée dans la littérature (alerte précoce ou projection)
  comp = comparabilité historique et internationale
priorité = 0.35*rel + 0.25*pred + 0.25*av + 0.15*comp   (sur 5)
Les codes de séries marqués "à confirmer" sont vérifiés par le connecteur à la première ingestion
(un code absent lève une erreur journalisée, jamais une valeur par défaut).
"""
from __future__ import annotations
import pathlib, yaml

FAMILIES = {
    1: "Dette publique et privée",
    2: "Politique monétaire et liquidité",
    3: "Banques et stabilité financière",
    4: "Valorisations et levier",
    5: "Richesse et inégalités de capital",
    6: "Technologie et productivité",
    7: "Travail et démographie",
    8: "Géopolitique et commerce",
    9: "Énergie et ressources naturelles",
    10: "Vulnérabilités souveraines et externes",
}

CAT: list[dict] = []


def I(id, fam, name, d, interp, unit, cov, hist, freq, src, conn, code, lim, upd,
      rel, av, pred, comp, f="Série publiée telle quelle"):
    CAT.append(dict(
        id=id, family=fam, family_name=FAMILIES[fam], name=name, definition=d,
        interpretation=interp, formula=f, unit=unit, coverage=cov, history=hist,
        frequency=freq, primary_source=src, retrieval=dict(connector=conn, code=code),
        limitations=lim, update_frequency=upd,
        scores=dict(relevance=rel, availability=av, predictive=pred, comparability=comp),
        priority=round(0.35 * rel + 0.25 * pred + 0.25 * av + 0.15 * comp, 2)))


A, Q, M, D = "Annuelle", "Trimestrielle", "Mensuelle", "Quotidienne"

# ---------------------------------------------------------------- 1. Dette
I("gov_debt_gdp", 1, "Dette publique brute / PIB", "Dette brute des administrations publiques en % du PIB nominal.",
  "Mesure le stock à refinancer ; ne dit rien à elle seule de la soutenabilité (taux, maturité, devise).",
  "% PIB", "~190 pays", "1980+ (WEO), 1800+ via Historical Public Debt Database", A, "FMI, WEO / Historical Public Debt Database",
  "imf_datamapper", "GGXWDG_NGDP", "Définitions nationales hétérogènes (périmètre des APU, valorisation).", "Avril / octobre", 5, 5, 3, 4)
I("gov_net_debt_gdp", 1, "Dette publique nette / PIB", "Dette brute moins actifs financiers liquides des APU.",
  "Plus pertinente pour les pays à gros actifs (Norvège, Japon).", "% PIB", "~120 pays", "1990+ selon pays", A, "FMI, WEO",
  "imf_datamapper", "GGXWDN_NGDP", "Couverture incomplète, définition des actifs variable.", "Avril / octobre", 4, 3, 2, 3)
I("fiscal_balance_gdp", 1, "Solde budgétaire / PIB", "Capacité (+) ou besoin (−) de financement des APU.",
  "Flux qui alimente la dette ; un déficit persistant hors récession signale un problème structurel.", "% PIB", "~190 pays", "1980+", A,
  "FMI, WEO", "imf_datamapper", "GGXCNL_NGDP", "Mesures ponctuelles et révisions fréquentes.", "Avril / octobre", 5, 5, 3, 4)
I("primary_balance_gdp", 1, "Solde primaire / PIB", "Solde budgétaire hors charges d'intérêts.",
  "Terme pb de l'identité de la dette ; l'effort nécessaire pour stabiliser la dette se lit contre (r−g).", "% PIB", "~190 pays", "1990+", A,
  "FMI, WEO", "imf_datamapper", "GGXONLB_NGDP", "Mesure des intérêts parfois nette des revenus d'intérêts.", "Avril / octobre", 5, 4, 3, 4)
I("interest_exp_gdp", 1, "Charge d'intérêts publique / PIB", "Intérêts payés par les APU en % du PIB.",
  "Coût réel du stock de dette ; sa hausse évince les autres dépenses.", "% PIB", "~190 pays", "1990+", A, "FMI, WEO (calculé)",
  "imf_datamapper", "GGXONLB_NGDP − GGXCNL_NGDP", "Approximation : solde primaire − solde global.", "Avril / octobre", 5, 4, 3, 4,
  f="interest = primary_balance − fiscal_balance")
I("interest_revenue", 1, "Intérêts / recettes publiques", "Part des recettes publiques absorbée par les intérêts.",
  "Indicateur de capacité de paiement plus parlant que dette/PIB pour les émergents.", "% recettes", "~150 pays", "1990+", A,
  "Banque mondiale, WDI", "worldbank", "GC.XPN.INTP.RV.ZS", "Trous dans les séries, base caisse des administrations centrales.", "Annuelle (juillet)", 4, 4, 3, 3)
I("effective_interest_rate", 1, "Taux d'intérêt effectif sur la dette publique", "Intérêts de l'année / dette de fin d'année précédente.",
  "Terme r de l'identité ; converge lentement vers les taux de marché selon la maturité.", "%", "~190 pays", "1990+", A, "Calcul GFIC sur FMI WEO",
  "derived", "interest_exp_gdp, gov_debt_gdp", "Sensible aux ajustements de stock et de change.", "Avril / octobre", 5, 4, 3, 4,
  f="r_eff(t) = interest(t) / debt(t−1)")
I("debt_stabilizing_pb", 1, "Solde primaire stabilisant la dette", "Solde primaire qui maintient dette/PIB constant.",
  "Écart avec le solde primaire réel = effort budgétaire requis.", "% PIB", "~190 pays", "1990+", A, "Calcul GFIC",
  "derived", "gov_debt_gdp, effective_interest_rate, nominal_gdp_growth", "Hérite des incertitudes de r et g.", "Avril / octobre", 5, 4, 3, 4,
  f="pb* = d(t−1) × (r − g)/(1 + g)")
I("private_credit_gdp", 1, "Crédit total au secteur privé non financier / PIB", "Prêts et titres de dette de toutes sources (banques, marchés, étranger) aux ménages et sociétés non financières.",
  "Variable centrale de la littérature (Schularick & Taylor 2012) : l'expansion rapide du crédit précède les crises bancaires.", "% PIB",
  "44 économies", "1940s+ selon pays", Q, "BIS, Total credit statistics", "bis", "WS_TC/Q.{CC}.P.A.M.770.A", "Couverture limitée aux grandes économies.",
  "Trimestrielle (~4 mois de délai)", 5, 4, 5, 5)
I("household_debt_gdp", 1, "Dette des ménages / PIB", "Crédit total aux ménages et ISBLSM.", "Vulnérabilité immobilière et consommation ; signal de long terme (Mian & Sufi).",
  "% PIB", "44 économies", "1950s+ selon pays", Q, "BIS, Total credit statistics", "bis", "WS_TC/Q.{CC}.H.A.M.770.A", "Couverture limitée.", "Trimestrielle", 5, 4, 4, 5)
I("nfc_debt_gdp", 1, "Dette des sociétés non financières / PIB", "Crédit total aux SNF.", "Levier des entreprises, exposé aux hausses de taux et aux chocs de profit.",
  "% PIB", "44 économies", "1950s+ selon pays", Q, "BIS, Total credit statistics", "bis", "WS_TC/Q.{CC}.N.A.M.770.A", "Inclut les prêts intragroupes dans certains pays.", "Trimestrielle", 5, 4, 4, 4)
I("gov_debt_bis_market", 1, "Dette publique en valeur de marché / PIB", "Dette des APU, données BIS harmonisées.", "Comparabilité internationale meilleure que les définitions nationales.",
  "% PIB", "44 économies", "1990s+", Q, "BIS, Total credit statistics", "bis", "WS_TC/Q.{CC}.G.A.M.770.A", "Valeur de marché ou nominale selon pays.", "Trimestrielle", 4, 4, 3, 5)
I("private_debt_imf_gdd", 1, "Dette privée (Global Debt Database) / PIB", "Prêts et titres des ménages et SNF, base FMI.", "Couverture plus large que la BIS (pays émergents et en développement).",
  "% PIB", "~190 pays", "1950+ selon pays", A, "FMI, Global Debt Database", "imf_datamapper", "PVD_LS (à confirmer)", "Couverture des titres incomplète pour les pays à faible revenu.", "Annuelle", 4, 4, 3, 3)
I("global_debt_total", 1, "Dette mondiale totale", "Dette des États, ménages, SNF et secteur financier, monde.", "Agrégat de contexte ; peu prédictif seul.",
  "Md USD / % PIB", "Monde, ~60 pays", "1999+", Q, "IIF, Global Debt Monitor", "file", "Publication IIF (accès membres)", "Données détaillées payantes ; seuls les chiffres publiés en communiqué sont utilisables.", "Trimestrielle", 3, 2, 2, 3)
I("debt_avg_maturity", 1, "Maturité moyenne de la dette publique", "Durée moyenne restant à courir de la dette négociable de l'État.",
  "Plus elle est longue, plus le choc de taux met du temps à passer dans r effectif.", "Années", "OCDE + ~30 émergents", "2000+", A,
  "OCDE, Sovereign Borrowing Outlook ; agences de la dette", "file", "Rapports OCDE / DMO", "Pas d'API harmonisée.", "Annuelle", 5, 2, 3, 3)
I("gov_debt_fx_share", 1, "Part de la dette publique en devises", "Dette publique libellée en devises étrangères / dette totale.",
  "Canal du « péché originel » : une dépréciation gonfle la dette.", "%", "~80 pays", "2000s+", Q, "Banque mondiale, Quarterly Public Sector Debt", "worldbank", "QPSD (à confirmer)", "Déclaratif, couverture inégale.", "Trimestrielle", 5, 3, 4, 3)
I("gov_debt_nonresident", 1, "Dette publique détenue par les non-résidents", "Part de la dette publique détenue par des investisseurs étrangers.",
  "Risque d'arrêt brutal des financements (sudden stop).", "%", "~25 avancés + ~25 émergents", "2004+", Q, "Arslanalp & Tsuda, Sovereign Investor Base (FMI)", "file", "Fichier Excel FMI", "Mises à jour irrégulières.", "Semestrielle", 4, 2, 4, 3)
I("contingent_liabilities", 1, "Passifs conditionnels publics", "Garanties publiques, dette des entreprises publiques, risques bancaires implicites.",
  "Source fréquente de hausses de dette non anticipées (ajustements stock-flux).", "% PIB", "Partielle", "Irrégulière", A, "FMI, Fiscal Monitor / Bova et al. (2016)", "file", "Bases FMI ponctuelles", "Pas de série harmonisée ; mesure très imparfaite.", "Irrégulière", 4, 1, 3, 2)
I("private_credit_aum", 1, "Encours du crédit privé (direct lending)", "Actifs gérés par les fonds de crédit privé.",
  "Migration du risque hors du périmètre bancaire.", "Md USD", "Mondial", "2000+", A, "FMI GFSR ; fournisseurs commerciaux", "paid", "Preqin / PitchBook (payant)", "Données propriétaires ; seules les estimations publiées par le FMI sont utilisables.", "Annuelle", 4, 1, 3, 2)

# ---------------------------------------------------------------- 2. Monétaire
I("policy_rate", 2, "Taux directeur", "Taux de politique monétaire de la banque centrale.", "Orientation monétaire ; les cycles de resserrement précèdent souvent les crises.",
  "%", "~40 banques centrales", "1946+ selon pays", M, "BIS, Central bank policy rates", "bis", "WS_CBPOL/M.{CC}", "Instruments différents selon les pays.", "Hebdomadaire", 5, 4, 4, 4)
I("real_policy_rate", 2, "Taux directeur réel", "Taux directeur moins inflation sur 12 mois.", "Mesure du caractère restrictif ; un taux réel durablement négatif nourrit les bulles.",
  "%", "~40 pays", "1960+", M, "Calcul GFIC (BIS + IPC)", "derived", "policy_rate, cpi_inflation", "Inflation passée ≠ anticipée.", "Mensuelle", 5, 4, 4, 4, f="policy_rate − cpi_inflation_yoy")
I("cpi_inflation", 2, "Inflation (IPC)", "Variation annuelle de l'indice des prix à la consommation.", "Ancrage des anticipations et contrainte sur les banques centrales.",
  "% a/a", "~190 pays", "1960+", M, "FMI WEO / Banque mondiale", "imf_datamapper", "PCPIPCH", "Paniers nationaux différents.", "Mensuelle", 5, 5, 3, 4)
I("us_10y_yield", 2, "Rendement du Trésor US à 10 ans", "Taux de marché du Trésor américain à 10 ans.", "Prix mondial du temps ; référence de valorisation de tous les actifs.",
  "%", "États-Unis", "1962+", D, "Federal Reserve (H.15) via FRED", "fred", "DGS10", "Pays unique.", "Quotidienne", 5, 5, 4, 5)
I("term_spread_us", 2, "Pente de la courbe US (10 ans − 3 mois)", "Écart de rendement 10 ans moins 3 mois.", "L'inversion a précédé les récessions US depuis 1970 (Estrella & Mishkin).",
  "points de %", "États-Unis", "1982+", D, "FRED", "fred", "T10Y3M", "Pouvoir prédictif possiblement affaibli par les QE.", "Quotidienne", 4, 5, 5, 5)
I("term_spread_country", 2, "Pente de la courbe (10 ans − court terme)", "Taux long moins taux court, par pays.", "Signal de cycle dans les pays avancés.",
  "points de %", "OCDE", "1980+", M, "OCDE, Main Economic Indicators", "oecd", "IRLTLT01 − IR3TIB01 (à confirmer)", "Couverture émergents faible.", "Mensuelle", 3, 4, 4, 4)
I("cb_balance_sheet_gdp", 2, "Bilan de la banque centrale / PIB", "Actif total de la banque centrale en % du PIB.", "Ampleur de l'assouplissement quantitatif et de la domination budgétaire potentielle.",
  "% PIB", "Fed, BCE, BoJ, BoE", "2002+ (Fed)", M, "FRED (WALCL), BCE, BoJ", "fred", "WALCL", "Comparabilité limitée entre régimes opérationnels.", "Hebdomadaire", 4, 4, 2, 3, f="actif_total / PIB_nominal_annualisé")
I("broad_money_growth", 2, "Croissance de la masse monétaire large", "Variation annuelle de M2/M3.", "Liquidité ; signal faible mais utile en régime inflationniste.",
  "% a/a", "~170 pays", "1960+", M, "FMI IFS / FRED (M2SL)", "fred", "M2SL", "Définitions nationales.", "Mensuelle", 3, 4, 2, 3)
I("global_liquidity_usd_credit", 2, "Crédit en dollars aux non-résidents", "Crédit en USD accordé aux emprunteurs hors des États-Unis (BIS GLI).",
  "Canal du cycle financier mondial (Rey 2013) : son retournement précède les crises émergentes.", "Md USD / % a/a", "Monde", "2000+", Q, "BIS, Global liquidity indicators", "bis", "WS_GLI (à confirmer)", "Agrégat mondial uniquement.", "Trimestrielle", 4, 4, 4, 4)
I("hy_spread_us", 2, "Spread high yield US", "Écart entre obligations d'entreprises spéculatives et Trésor.", "Prix du risque de crédit ; spreads très bas = complaisance.",
  "points de base", "États-Unis", "1996+", D, "ICE BofA via FRED", "fred", "BAMLH0A0HYM2", "Licence ICE : historique limité à 3 ans sur FRED.", "Quotidienne", 4, 3, 4, 4)
I("ig_spread_us", 2, "Spread investment grade US", "Écart des obligations d'entreprises notées IG.", "Tension de financement des grandes entreprises.",
  "points de base", "États-Unis", "1996+", D, "ICE BofA via FRED", "fred", "BAMLC0A0CM", "Même limite de licence.", "Quotidienne", 3, 3, 3, 4)
I("vix", 2, "VIX", "Volatilité implicite à 30 jours du S&P 500.", "Aversion au risque ; un VIX bas prolongé précède souvent les retournements (paradoxe de la volatilité).",
  "Indice", "États-Unis", "1990+", D, "CBOE via FRED", "fred", "VIXCLS", "Pays unique.", "Quotidienne", 4, 5, 3, 4)
I("nfci", 2, "Indice des conditions financières (NFCI)", "Indice composite de 105 indicateurs, Fed de Chicago.", "Valeur positive = conditions plus tendues que la moyenne.",
  "Écart-type", "États-Unis", "1971+", "Hebdomadaire", "Fed de Chicago via FRED", "fred", "NFCI", "Pondérations révisées.", "Hebdomadaire", 4, 5, 4, 4)
I("stlfsi", 2, "Indice de stress financier de St. Louis", "Composite de 18 séries de taux, spreads et volatilité.", "0 = stress normal.",
  "Écart-type", "États-Unis", "1993+", "Hebdomadaire", "Fed de St. Louis via FRED", "fred", "STLFSI4", "Pays unique.", "Hebdomadaire", 3, 5, 3, 4)
I("ciss_ea", 2, "CISS zone euro", "Indicateur composite de stress systémique de la BCE.", "Capte la corrélation entre segments de marché.",
  "Indice 0-1", "Zone euro + pays", "1999+", D, "BCE", "ecb", "CISS/D.U2.Z0Z.4F.EC.SS_CIN.IDX", "Spécifique à l'Europe.", "Hebdomadaire", 4, 4, 3, 4)
I("inflation_expect_5y5y", 2, "Anticipations d'inflation 5 ans dans 5 ans (US)", "Point mort d'inflation à terme.", "Ancrage de long terme ; une dérive signale une perte de crédibilité.",
  "%", "États-Unis", "2003+", D, "FRED", "fred", "T5YIFR", "Inclut une prime de liquidité.", "Quotidienne", 4, 5, 3, 4)
I("usd_broad_index", 2, "Indice large du dollar", "Taux de change effectif nominal du dollar.", "Dollar fort = resserrement mondial des conditions financières.",
  "Indice", "Monde", "2006+", D, "Fed via FRED", "fred", "DTWEXBGS", "Rupture de série en 2006.", "Quotidienne", 4, 5, 4, 4)

# ---------------------------------------------------------------- 3. Banques
I("bank_capital_assets", 3, "Capital bancaire / actifs", "Fonds propres sur actifs totaux non pondérés.", "Coussin d'absorption des pertes ; ratio de levier.",
  "%", "~140 pays", "2000+", A, "FMI FSI via Banque mondiale", "worldbank", "FB.BNK.CAPA.ZS", "Normes comptables différentes.", "Annuelle", 4, 4, 3, 3)
I("tier1_rwa", 3, "Tier 1 / actifs pondérés", "Fonds propres de base sur actifs pondérés des risques.", "Solvabilité réglementaire.",
  "%", "~140 pays", "2005+", Q, "FMI, Financial Soundness Indicators", "imf_sdmx", "FSI/FS_ODX_ACN_RWA (à confirmer)", "Pondérations internes des banques.", "Trimestrielle", 4, 4, 2, 3)
I("npl_ratio", 3, "Prêts non performants / prêts bruts", "Part des créances douteuses.", "Indicateur retardé : monte pendant la crise, pas avant.",
  "%", "~140 pays", "2000+", A, "FMI FSI via Banque mondiale", "worldbank", "FB.AST.NPER.ZS", "Définitions du défaut différentes ; signal tardif.", "Annuelle", 4, 4, 2, 3)
I("bank_roa", 3, "Rendement des actifs bancaires", "Résultat net / actifs moyens.", "Rentabilité ; capacité à reconstituer le capital.",
  "%", "~140 pays", "2000+", A, "FMI FSI / Banque mondiale GFDD", "worldbank", "GFDD.EI.05", "Cyclique.", "Annuelle", 3, 4, 2, 3)
I("bank_liquid_assets", 3, "Actifs liquides / passifs court terme", "Liquidité bancaire.", "Résistance à une fuite des dépôts.",
  "%", "~140 pays", "2005+", Q, "FMI FSI", "imf_sdmx", "FSI (à confirmer)", "Définitions nationales.", "Trimestrielle", 4, 3, 3, 3)
I("bank_credit_deposits", 3, "Crédit bancaire / dépôts", "Prêts au secteur privé sur dépôts bancaires.", "> 100 % = dépendance au financement de marché, plus volatil.",
  "%", "~170 pays", "1960+", A, "Banque mondiale, GFDD", "worldbank", "GFDD.SI.04", "Mise à jour lente.", "Annuelle", 4, 4, 4, 3)
I("bank_zscore", 3, "Z-score bancaire", "Distance au défaut du système bancaire.", "Plus bas = plus fragile.",
  "Ratio", "~170 pays", "1990s+", A, "Banque mondiale, GFDD", "worldbank", "GFDD.SI.01", "Construit sur données comptables agrégées.", "Annuelle", 3, 4, 3, 3,
  f="(ROA + capital/actifs) / σ(ROA)")
I("bank_concentration", 3, "Concentration bancaire", "Part des actifs détenus par les 3 plus grandes banques.", "Too-big-to-fail et risque de concentration.",
  "%", "~170 pays", "1990s+", A, "Banque mondiale, GFDD", "worldbank", "GFDD.OI.01", "Données Bankscope/Orbis.", "Annuelle", 3, 4, 2, 3)
I("cross_border_claims", 3, "Créances bancaires transfrontières", "Créances des banques déclarantes BIS sur chaque pays.", "Canal de contagion internationale ; base du modèle de réseau.",
  "Md USD", "~200 contreparties", "1977+", Q, "BIS, Locational/Consolidated banking statistics", "bis", "WS_CBS_PUB (à confirmer)", "Base nationalité vs résidence.", "Trimestrielle", 5, 4, 4, 4)
I("bank_sovereign_exposure", 3, "Exposition des banques à leur souverain", "Titres publics domestiques détenus par les banques / actifs.",
  "Boucle banques-États (zone euro 2010-12).", "% actifs", "UE + ~30 émergents", "2008+", Q, "BCE / EBA ; FMI (Arslanalp-Tsuda)", "ecb", "BSI (à confirmer)", "Couverture hors UE partielle.", "Mensuelle", 5, 3, 4, 3)
I("nbfi_assets_share", 3, "Part des actifs de l'intermédiation non bancaire", "Actifs des intermédiaires financiers non bancaires / actifs financiers totaux.",
  "Migration du risque vers des entités moins régulées.", "%", "29 juridictions", "2002+", A, "FSB, Global Monitoring Report on NBFI", "file", "Annexe Excel FSB", "Publication annuelle, pas d'API.", "Annuelle (décembre)", 5, 2, 3, 3)
I("systemic_banking_crisis", 3, "Crise bancaire systémique (variable cible)", "Indicatrice de début de crise bancaire systémique.", "Variable cible de l'alerte précoce.",
  "0/1", "~165 pays", "1970-2017", A, "Laeven & Valencia (2018)", "file", "Base Excel FMI (WP/18/206)", "Datation fondée sur l'intensité des réponses publiques ; arrêtée à 2017, à compléter.", "Irrégulière", 5, 3, 5, 4)
I("jst_crisis", 3, "Crise bancaire (Jordà-Schularick-Taylor)", "Indicatrice de crise pour 18 économies avancées.", "Seconde datation pour tester la robustesse du backtest.",
  "0/1", "18 pays avancés", "1870-2020", A, "Macrohistory Database (JST)", "file", "JSTdatasetR6.xlsx", "Échantillon limité aux pays avancés.", "Irrégulière", 4, 3, 5, 5)

# ---------------------------------------------------------------- 4. Valorisations
I("credit_gap", 4, "Écart crédit/PIB à sa tendance (credit gap)", "Écart du ratio crédit/PIB à sa tendance HP unilatérale (λ = 400 000).",
  "Meilleur indicateur unique d'alerte des crises bancaires (Drehmann & Juselius 2014) ; base du coussin contracyclique (> 2 pts).",
  "points de PIB", "44 économies", "1960s+", Q, "BIS, Credit-to-GDP gaps", "bis", "WS_CREDIT_GAP/Q.{CC}.P.A.C", "Filtre HP sensible aux fins de séries ; faux signaux lors de rattrapages.", "Trimestrielle", 5, 4, 5, 5,
  f="gap = crédit/PIB − tendance_HP_unilatérale(λ=400 000)")
I("credit_growth_real", 4, "Croissance réelle du crédit privé (3 ans)", "Variation sur 3 ans du crédit privé déflaté.", "Signal de boom de crédit (Schularick & Taylor 2012).",
  "% sur 3 ans", "44 économies", "1960s+", Q, "Calcul GFIC sur BIS", "derived", "private_credit_gdp, cpi", "Choix de l'horizon.", "Trimestrielle", 5, 4, 5, 5, f="Δ3a ln(crédit_nominal / IPC)")
I("dsr_private", 4, "Ratio de service de la dette du secteur privé", "Intérêts + amortissements / revenu.", "Pouvoir prédictif élevé à 1-2 ans (Drehmann & Juselius 2014).",
  "% revenu", "32 économies", "1999+", Q, "BIS, Debt service ratios", "bis", "WS_DSR/Q.{CC}.P", "Hypothèses de maturité moyenne.", "Trimestrielle", 5, 3, 5, 4)
I("dsr_households", 4, "Ratio de service de la dette des ménages", "Service de la dette des ménages / revenu disponible.", "Stress des ménages face aux hausses de taux.",
  "% revenu", "17 économies", "1999+", Q, "BIS, Debt service ratios", "bis", "WS_DSR/Q.{CC}.H", "Couverture réduite.", "Trimestrielle", 4, 3, 4, 4)
I("house_price_real", 4, "Prix immobiliers résidentiels réels", "Indice des prix du logement déflaté par l'IPC.", "Bulles immobilières : précurseur majeur des crises bancaires.",
  "Indice 2010=100", "~60 pays", "1970+ (avancés)", Q, "BIS, Residential property prices", "bis", "WS_SPP/Q.{CC}.R.628", "Méthodes nationales hétérogènes.", "Trimestrielle", 5, 4, 5, 4)
I("house_price_gap", 4, "Écart des prix immobiliers réels à leur tendance", "Écart en % à la tendance HP unilatérale.", "Complète le credit gap.",
  "%", "~60 pays", "1975+", Q, "Calcul GFIC sur BIS", "derived", "house_price_real", "Sensibilité au filtre.", "Trimestrielle", 5, 4, 4, 4, f="100 × (ln P − tendance_HP(ln P))")
I("price_to_income", 4, "Prix du logement / revenu", "Ratio prix/revenu disponible par habitant.", "Accessibilité ; mesure de surévaluation.",
  "Indice", "OCDE", "1970+", Q, "OCDE, Analytical house prices", "oecd", "DF_HOUSE_PRICES (à confirmer)", "Indice, pas niveau.", "Trimestrielle", 4, 4, 4, 4)
I("price_to_rent", 4, "Prix du logement / loyers", "Ratio prix sur loyers.", "Rendement locatif implicite ; surévaluation.",
  "Indice", "OCDE", "1970+", Q, "OCDE, Analytical house prices", "oecd", "DF_HOUSE_PRICES (à confirmer)", "Loyers réglementés dans certains pays.", "Trimestrielle", 4, 4, 4, 4)
I("cre_prices", 4, "Prix de l'immobilier commercial", "Indice des prix de l'immobilier d'entreprise.", "Exposition bancaire et crédit privé.",
  "Indice", "~20 pays", "2000s+", Q, "BIS, Commercial property prices", "bis", "WS_CPP (à confirmer)", "Séries courtes, méthodes hétérogènes.", "Trimestrielle", 4, 2, 3, 2)
I("mcap_gdp", 4, "Capitalisation boursière / PIB", "Valeur des sociétés cotées domestiques en % du PIB.", "Valorisation agrégée (« ratio Buffett »).",
  "% PIB", "~100 pays", "1975+", A, "Banque mondiale, WDI", "worldbank", "CM.MKT.LCAP.GD.ZS", "Biais des multinationales cotées.", "Annuelle", 4, 4, 3, 3)
I("cape_us", 4, "CAPE de Shiller (S&P 500)", "Prix / moyenne des bénéfices réels sur 10 ans.", "Prévoit mal le timing, mais assez bien les rendements à 10 ans.",
  "Ratio", "États-Unis", "1871+", M, "R. Shiller, Yale (fichier ie_data.xls)", "file", "ie_data.xls", "Pas d'API ; un seul pays.", "Mensuelle", 4, 3, 4, 5)
I("equity_return_3y", 4, "Rendement réel des actions sur 3 ans", "Performance réelle cumulée de l'indice principal.", "Euphorie de marché.",
  "%", "~40 pays", "1970+", M, "Calcul GFIC (indices OCDE/BIS)", "derived", "share_prices_oecd, cpi", "Indices de prix, hors dividendes.", "Mensuelle", 3, 4, 3, 4, f="Δ3a ln(indice/IPC)")
I("share_prices_oecd", 4, "Indice des cours boursiers", "Indice large des actions, OCDE.", "Brique des calculs de valorisation.",
  "Indice", "OCDE + partenaires", "1960s+", M, "OCDE, MEI", "oecd", "SPASTT01 (à confirmer)", "Composition différente selon pays.", "Mensuelle", 3, 4, 3, 4)
I("margin_debt_us", 4, "Dette sur marge (FINRA)", "Encours des achats de titres à crédit.", "Levier des investisseurs particuliers.",
  "Md USD", "États-Unis", "1997+", M, "FINRA, margin statistics", "file", "Fichier Excel FINRA", "Pas d'API.", "Mensuelle", 3, 3, 3, 3)
I("index_concentration", 4, "Concentration des indices (top 10 du S&P 500)", "Poids des 10 premières capitalisations.", "Concentration historiquement associée aux fins de rallyes étroits.",
  "%", "États-Unis", "1980+", M, "S&P Dow Jones Indices", "paid", "Données S&P (payantes)", "Données propriétaires ; reconstitution partielle possible.", "Mensuelle", 4, 1, 3, 3)
I("stablecoin_supply", 4, "Offre de stablecoins", "Capitalisation totale des stablecoins.", "Nouveau canal de run et de demande de titres courts du Trésor.",
  "Md USD", "Mondial", "2018+", D, "DefiLlama API", "file", "stablecoins.llama.fi (à autoriser)", "Données on-chain, méthodologie privée.", "Quotidienne", 3, 3, 2, 2)

# ---------------------------------------------------------------- 5. Richesse
I("wealth_share_top1", 5, "Part de la richesse du top 1 %", "Part de la richesse nette personnelle détenue par le 1 % le plus riche (adultes, partage égal).",
  "Concentration du capital ; base du modèle W(i,t).", "%", "~170 pays + régions", "1995+ (monde), 1800s+ (certains pays)", A, "World Inequality Database", "wid", "shweal_p99p100_992_j", "Fortement modélisé dans les pays sans registres fiscaux.", "Annuelle", 5, 4, 2, 3)
I("wealth_share_top01", 5, "Part de la richesse du top 0,1 %", "Part de la richesse du 0,1 % le plus riche.", "Extrême concentration.",
  "%", "~170 pays", "1995+", A, "World Inequality Database", "wid", "shweal_p99.9p100_992_j", "Incertitude élevée au sommet.", "Annuelle", 5, 4, 2, 3)
I("wealth_share_top10", 5, "Part de la richesse du top 10 %", "Part du décile supérieur.", "Indicateur de concentration de référence.",
  "%", "~170 pays", "1995+", A, "World Inequality Database", "wid", "shweal_p90p100_992_j", "Modélisé.", "Annuelle", 5, 4, 2, 3)
I("wealth_share_bottom50", 5, "Part de la richesse des 50 % du bas", "Part de la moitié inférieure.", "Accès au capital et à l'investissement.",
  "%", "~170 pays", "1995+", A, "World Inequality Database", "wid", "shweal_p0p50_992_j", "Proche de zéro, sensible aux dettes.", "Annuelle", 5, 4, 2, 3)
I("income_share_top10", 5, "Part du revenu du top 10 %", "Part du revenu national avant impôt.", "Répartition des fruits de la croissance.",
  "%", "~170 pays", "1980+", A, "World Inequality Database", "wid", "sptinc_p90p100_992_j", "Comptes nationaux distributifs modélisés.", "Annuelle", 5, 4, 2, 4)
I("income_share_top1", 5, "Part du revenu du top 1 %", "Part du revenu avant impôt du centile supérieur.", "Capture des gains par le sommet.",
  "%", "~170 pays", "1980+", A, "World Inequality Database", "wid", "sptinc_p99p100_992_j", "Idem.", "Annuelle", 4, 4, 2, 4)
I("income_share_bottom50", 5, "Part du revenu des 50 % du bas", "Part du revenu de la moitié inférieure.", "Demande de consommation des ménages à forte propension à consommer.",
  "%", "~170 pays", "1980+", A, "World Inequality Database", "wid", "sptinc_p0p50_992_j", "Idem.", "Annuelle", 5, 4, 2, 4)
I("income_gini", 5, "Gini des revenus", "Coefficient de Gini du revenu ou de la consommation.", "Inégalité globale (0 = égalité).",
  "0-100", "~170 pays", "1980+ (trous)", A, "Banque mondiale, PIP", "worldbank", "SI.POV.GINI", "Enquêtes irrégulières, revenu vs consommation.", "Annuelle", 4, 3, 2, 2)
I("wealth_income_ratio", 5, "Ratio patrimoine national / revenu national", "Richesse nationale nette rapportée au revenu national (β de Piketty).",
  "Poids du capital dans l'économie ; β élevé = rente et héritage plus importants.", "Ratio", "~40 pays", "1970+", A, "World Inequality Database", "wid", "wwealn_999_i", "Valorisations de marché volatiles.", "Annuelle", 4, 3, 2, 4)
I("labor_share", 5, "Part du travail dans le revenu", "Rémunération du travail (y compris indépendants) / PIB.", "Partage capital-travail ; canal clé de l'automatisation.",
  "% PIB", "~190 pays", "2004+", A, "OIT, indicateur ODD 10.4.1", "ilo", "LAP_2GDP_NOC_RT", "Traitement des revenus mixtes modélisé.", "Annuelle", 5, 4, 2, 4)
I("labor_share_pwt", 5, "Part du travail (Penn World Table)", "Part du travail, série longue.", "Profondeur historique pour 1980+.",
  "Ratio", "~140 pays", "1950-2019", A, "Penn World Table 10.x (Groningen)", "file", "pwt100.xlsx : labsh", "Fin de série 2019.", "Irrégulière", 4, 3, 2, 4)
I("capital_income_share", 5, "Part du capital dans le revenu", "Complément de la part du travail.", "Rendement capté par les détenteurs d'actifs.",
  "% PIB", "~190 pays", "2004+", A, "Calcul GFIC sur OIT", "derived", "labor_share", "Hérite des limites OIT.", "Annuelle", 4, 4, 2, 4, f="1 − labor_share")
I("hh_net_worth_us", 5, "Patrimoine net des ménages US", "Actifs moins passifs des ménages (comptes financiers Z.1).", "Effet richesse et vulnérabilité aux prix d'actifs.",
  "Md USD", "États-Unis", "1945+", Q, "Fed, Financial Accounts Z.1 via FRED", "fred", "TNWBSHNO", "Pays unique.", "Trimestrielle", 4, 5, 2, 5)
I("dfa_top1_us", 5, "Part du top 1 % dans la richesse US (DFA)", "Comptes financiers distributifs de la Fed.", "Concentration mesurée sur comptes officiels.",
  "%", "États-Unis", "1989+", Q, "Fed, Distributional Financial Accounts", "file", "dfa-networth-shares.csv", "Pas d'API formelle ; fichier CSV.", "Trimestrielle", 4, 4, 2, 4)
I("equity_held_top10_us", 5, "Actions détenues par le top 10 % (US)", "Part des actions et fonds détenus par le décile supérieur.", "Qui capte la hausse des marchés et de l'IA.",
  "%", "États-Unis", "1989+", Q, "Fed, DFA", "file", "dfa-corporate-equities.csv", "Idem.", "Trimestrielle", 5, 4, 2, 4)
I("homeownership_rate", 5, "Taux de propriétaires", "Part des ménages propriétaires de leur logement.", "Accès au patrimoine pour les classes moyennes.",
  "%", "UE + États-Unis", "1965+ (US), 2003+ (UE)", A, "FRED (RHORUSQ156N) ; Eurostat ilc_lvho02", "fred", "RHORUSQ156N", "Définitions différentes.", "Trimestrielle / annuelle", 3, 4, 2, 3)
I("net_wealth_tax_revenue", 5, "Recettes des impôts sur le patrimoine", "Impôts récurrents sur la fortune nette (OCDE 4200) et successions (4300) en % du PIB.",
  "Terme T du modèle de richesse.", "% PIB", "OCDE", "1965+", A, "OCDE, Revenue Statistics", "oecd", "REV 4200/4300 (à confirmer)", "OCDE uniquement.", "Annuelle", 4, 4, 1, 4)
I("inheritance_flow", 5, "Flux successoral / revenu national", "Valeur annuelle des héritages et donations.", "Poids de l'héritage dans la reproduction des inégalités.",
  "% revenu national", "~10 pays", "1900+ selon pays", A, "Piketty, Alvaredo, Garbinti et al. (WID)", "file", "Séries de recherche WID", "Très peu de pays.", "Irrégulière", 4, 1, 1, 2)
I("billionaire_wealth_gdp", 5, "Fortune des milliardaires / PIB mondial", "Richesse cumulée des milliardaires.", "Sommet de la distribution, mal capté par les enquêtes.",
  "% PIB", "Mondial", "1987+", A, "Forbes (publication)", "paid", "Classement Forbes", "Données éditoriales, licence restrictive.", "Annuelle", 3, 2, 1, 2)

# ---------------------------------------------------------------- 6. Technologie
I("labor_productivity_growth", 6, "Croissance de la productivité du travail", "Variation du PIB par heure travaillée.", "Moteur de long terme des salaires et de la soutenabilité de la dette.",
  "% a/a", "~190 pays (OIT), OCDE (heures)", "1991+", A, "OIT, GDP per hour worked ; OCDE PDB", "ilo", "GDP_2HRW_NOC_NB (à confirmer)", "Heures mal mesurées hors OCDE.", "Annuelle", 5, 4, 3, 4)
I("tfp_growth", 6, "Croissance de la productivité globale des facteurs", "Résidu de croissance non expliqué par capital et travail.", "Mesure de l'efficacité ; canal principal du scénario IA.",
  "% a/a", "~120 pays", "1954-2019", A, "Penn World Table (rtfpna)", "file", "pwt100.xlsx : rtfpna", "Résidu ; fin de série 2019 (compléter avec Conference Board).", "Irrégulière", 5, 3, 2, 3)
I("rd_gdp", 6, "Dépenses de R&D / PIB", "Dépenses intérieures brutes de R&D.", "Capacité d'innovation future.",
  "% PIB", "~120 pays", "1996+", A, "UNESCO via Banque mondiale", "worldbank", "GB.XPD.RSDV.GD.ZS", "Délais de publication de 2-3 ans.", "Annuelle", 4, 4, 2, 4)
I("hyperscaler_capex", 6, "Capex des hyperscalers", "Investissements de Microsoft, Alphabet, Amazon, Meta, Oracle.", "Intensité du cycle d'investissement IA ; risque de surinvestissement.",
  "Md USD", "5 entreprises", "2010+", Q, "SEC EDGAR (XBRL : PaymentsToAcquirePropertyPlantAndEquipment)", "file", "sec.gov API (à autoriser)", "Inclut des investissements non IA.", "Trimestrielle", 5, 3, 3, 3)
I("ai_private_investment", 6, "Investissement privé dans l'IA", "Financements privés dans les entreprises d'IA.", "Vague d'adoption et risque de bulle.",
  "Md USD", "~30 pays", "2013+", A, "Stanford AI Index", "file", "AI Index (données publiques)", "Données de tiers (Quid), changements de méthode.", "Annuelle", 4, 3, 2, 2)
I("semiconductor_sales", 6, "Ventes mondiales de semi-conducteurs", "Chiffre d'affaires mondial des semi-conducteurs.", "Cycle technologique et dépendance géographique.",
  "Md USD", "Mondial", "1986+", M, "WSTS / SIA", "file", "Communiqués SIA", "Données détaillées payantes.", "Mensuelle", 3, 3, 2, 3)
I("internet_users", 6, "Utilisateurs d'Internet", "Part de la population utilisant Internet.", "Pré-condition de diffusion de l'IA.",
  "% population", "~200 pays", "1990+", A, "UIT via Banque mondiale", "worldbank", "IT.NET.USER.ZS", "Estimations UIT.", "Annuelle", 3, 5, 1, 4)
I("high_tech_exports", 6, "Exportations de haute technologie", "Part des produits manufacturés de haute technologie dans les exportations.", "Positionnement technologique.",
  "% exportations manuf.", "~180 pays", "2007+", A, "Banque mondiale (Comtrade)", "worldbank", "TX.VAL.TECH.MF.ZS", "Biais d'assemblage (valeur brute, pas ajoutée).", "Annuelle", 3, 4, 1, 3)
I("patents_residents", 6, "Brevets déposés par des résidents", "Demandes de brevets par des résidents.", "Production d'innovation.",
  "Nombre", "~150 pays", "1980+", A, "OMPI via Banque mondiale", "worldbank", "IP.PAT.RESD", "Qualité très variable des brevets.", "Annuelle", 3, 4, 1, 3)
I("robot_density", 6, "Densité de robots industriels", "Robots pour 10 000 salariés de l'industrie.", "Exposition à l'automatisation physique.",
  "Robots / 10 000", "~40 pays", "1993+", A, "IFR, World Robotics", "paid", "Rapport IFR (payant)", "Licence ; seules les données publiées en communiqué sont utilisables.", "Annuelle", 4, 2, 2, 3)
I("genai_exposure", 6, "Exposition des emplois à l'IA générative", "Part de l'emploi dans des tâches exposées à l'IA générative.",
  "Exposition ≠ destruction : mesure un potentiel d'automatisation ou d'augmentation.", "% emploi", "~60 pays", "Ponctuel (2023, 2025)", A, "OIT (Gmyrek et al.) ; FMI (Cazzaniga et al. 2024)", "file", "Annexes des études", "Indicateur ponctuel, méthodologie fondée sur les tâches.", "Irrégulière", 5, 2, 1, 2)
I("datacenter_electricity", 6, "Consommation électrique des data centers", "Électricité consommée par les centres de données.", "Contrainte énergétique de l'IA.",
  "TWh", "Mondial + régions", "2015+", A, "AIE, Energy and AI", "file", "Rapport AIE", "Estimations modélisées.", "Annuelle", 4, 2, 1, 2)
I("corporate_profits_gdp", 6, "Profits des entreprises / PIB (US)", "Profits après impôts des sociétés en % du PIB.", "Capture de la valeur par le capital.",
  "% PIB", "États-Unis", "1947+", Q, "BEA via FRED", "fred", "CP / GDP", "Pays unique.", "Trimestrielle", 4, 5, 2, 5, f="CP / GDP")
I("ict_investment_share", 6, "Investissement TIC / investissement total", "Part des équipements TIC et logiciels dans la FBCF.", "Intensité numérique du capital.",
  "%", "OCDE", "1995+", A, "OCDE, comptes nationaux", "oecd", "SNA_TABLE (à confirmer)", "OCDE uniquement.", "Annuelle", 4, 3, 1, 3)
I("tech_market_concentration", 6, "Concentration des marchés technologiques", "Part de marché des 4 premiers acteurs (cloud, puces, IA).", "Rentes et risque systémique de dépendance.",
  "%", "Mondial", "2015+", A, "Synergy, TrendForce (données publiées)", "paid", "Rapports sectoriels", "Données propriétaires.", "Annuelle", 4, 1, 1, 2)

# ---------------------------------------------------------------- 7. Travail & démographie
I("unemployment_rate", 7, "Taux de chômage", "Chômeurs / population active (estimation modélisée OIT).", "Cycle et canal de déplacement technologique.",
  "%", "~190 pays", "1991+", A, "OIT via Banque mondiale", "worldbank", "SL.UEM.TOTL.ZS", "Estimations modélisées pour beaucoup de pays.", "Annuelle", 5, 5, 3, 4)
I("employment_ratio", 7, "Taux d'emploi", "Emploi / population de 15 ans et plus.", "Mesure moins sensible aux sorties d'activité.",
  "%", "~190 pays", "1991+", A, "OIT via Banque mondiale", "worldbank", "SL.EMP.TOTL.SP.ZS", "Idem.", "Annuelle", 4, 5, 2, 4)
I("youth_unemployment", 7, "Chômage des jeunes", "Chômage des 15-24 ans.", "Risque social et politique.",
  "%", "~190 pays", "1991+", A, "OIT via Banque mondiale", "worldbank", "SL.UEM.1524.ZS", "Idem.", "Annuelle", 4, 5, 2, 4)
I("old_age_dependency", 7, "Ratio de dépendance des personnes âgées", "65 ans et plus / 15-64 ans.", "Pression sur retraites, santé et épargne.",
  "%", "~200 pays", "1960+ ; projections ONU à 2100", A, "ONU, World Population Prospects", "worldbank", "SP.POP.DPND.OL", "Projections sensibles à la fécondité.", "Biennale (WPP)", 5, 5, 2, 5)
I("working_age_growth", 7, "Croissance de la population en âge de travailler", "Variation de la population 15-64 ans.", "Contribution démographique à la croissance potentielle.",
  "% a/a", "~200 pays", "1950-2100", A, "ONU, World Population Prospects", "un_wpp", "WPP2024 (à confirmer)", "Projections.", "Biennale", 5, 4, 2, 5)
I("population_total", 7, "Population totale", "Population résidente.", "Dénominateur des grandeurs par habitant.",
  "Personnes", "~200 pays", "1960+", A, "ONU via Banque mondiale", "worldbank", "SP.POP.TOTL", "Recensements irréguliers.", "Annuelle", 4, 5, 1, 5)
I("fertility_rate", 7, "Indice de fécondité", "Naissances par femme.", "Trajectoire démographique de long terme.",
  "Naissances/femme", "~200 pays", "1960+", A, "ONU via Banque mondiale", "worldbank", "SP.DYN.TFRT.IN", "Estimations.", "Annuelle", 4, 5, 1, 5)
I("life_expectancy", 7, "Espérance de vie", "Espérance de vie à la naissance.", "Durée des retraites, épargne de cycle de vie.",
  "Années", "~200 pays", "1960+", A, "ONU via Banque mondiale", "worldbank", "SP.DYN.LE00.IN", "Estimations.", "Annuelle", 3, 5, 1, 5)
I("real_wage_growth", 7, "Croissance des salaires réels", "Variation des salaires réels moyens.", "Partage des gains de productivité.",
  "% a/a", "~130 pays", "2006+", A, "OIT, Global Wage Report", "ilo", "Base OIT (à confirmer)", "Couverture irrégulière.", "Biennale", 4, 3, 2, 3)
I("pension_spending_gdp", 7, "Dépenses publiques de retraite / PIB", "Prestations vieillesse et survivants.", "Choc démographique sur les finances publiques.",
  "% PIB", "OCDE", "1980+", A, "OCDE, SOCX", "oecd", "SOCX_AGG (à confirmer)", "OCDE uniquement.", "Biennale", 4, 3, 1, 4)
I("health_spending_gdp", 7, "Dépenses de santé / PIB", "Dépense courante de santé.", "Pression budgétaire du vieillissement.",
  "% PIB", "~190 pays", "2000+", A, "OMS via Banque mondiale", "worldbank", "SH.XPD.CHEX.GD.ZS", "Délais de publication.", "Annuelle", 3, 5, 1, 4)
I("net_migration", 7, "Migration nette", "Immigrés moins émigrés.", "Ajustement démographique des pays vieillissants.",
  "Personnes", "~200 pays", "1960+", A, "ONU via Banque mondiale", "worldbank", "SM.POP.NETM", "Estimations résiduelles.", "Annuelle", 3, 5, 1, 4)
I("informal_employment", 7, "Emploi informel", "Part de l'emploi informel.", "Base fiscale étroite et vulnérabilité sociale.",
  "% emploi", "~100 pays", "2000+ (trous)", A, "OIT", "ilo", "EMP_NIFL (à confirmer)", "Enquêtes irrégulières.", "Irrégulière", 3, 2, 1, 2)

# ---------------------------------------------------------------- 8. Géopolitique
I("trade_openness", 8, "Ouverture commerciale", "Exportations + importations / PIB.", "Exposition à la fragmentation du commerce.",
  "% PIB", "~200 pays", "1960+", A, "Banque mondiale, WDI", "worldbank", "NE.TRD.GNFS.ZS", "Biais des petits pays et réexportations.", "Annuelle", 4, 5, 2, 4)
I("gpr_index", 8, "Indice de risque géopolitique (GPR)", "Fréquence d'articles de presse sur les tensions géopolitiques.", "Chocs géopolitiques et investissement.",
  "Indice (1985-2019 = 100)", "Monde + 44 pays", "1900+ (historique), 1985+", M, "Caldara & Iacoviello (2022)", "file", "data_gpr_export.xls", "Mesure médiatique (biais anglophone).", "Mensuelle", 4, 4, 3, 4)
I("epu_index", 8, "Incertitude de politique économique (EPU)", "Indice textuel d'incertitude économique.", "Report des investissements.",
  "Indice", "~25 pays + monde", "1985+", M, "Baker, Bloom & Davis", "file", "policyuncertainty.com (fichiers)", "Mesure médiatique.", "Mensuelle", 3, 4, 3, 4)
I("military_spending_gdp", 8, "Dépenses militaires / PIB", "Dépenses de défense.", "Réarmement, pression budgétaire et risque de conflit.",
  "% PIB", "~170 pays", "1960+", A, "SIPRI via Banque mondiale", "worldbank", "MS.MIL.XPND.GD.ZS", "Opacité de certains pays.", "Annuelle", 4, 5, 2, 4)
I("tariff_weighted", 8, "Droits de douane moyens pondérés", "Taux moyen appliqué, pondéré par les échanges.", "Protectionnisme.",
  "%", "~170 pays", "1988+", A, "Banque mondiale (WITS/TRAINS)", "worldbank", "TM.TAX.MRCH.WM.AR.ZS", "Retards et changements de nomenclature ; mal adapté aux hausses de 2025.", "Annuelle", 4, 4, 2, 3)
I("trade_interventions", 8, "Interventions commerciales nuisibles", "Nombre de mesures discriminatoires recensées.", "Fragmentation en temps réel.",
  "Nombre", "Mondial", "2008+", D, "Global Trade Alert", "file", "API GTA (clé requise)", "Comptage, pas intensité.", "Continue", 4, 3, 2, 3)
I("sanctions_active", 8, "Sanctions actives", "Nombre de régimes de sanctions en vigueur par pays.", "Exposition aux gels d'actifs et à la fragmentation.",
  "Nombre", "Mondial", "1950-2023", A, "Global Sanctions Database (Felbermayr et al.)", "file", "GSDB (sur demande)", "Mise à jour irrégulière.", "Irrégulière", 4, 2, 2, 3)
I("fdi_inflows_gdp", 8, "IDE entrants / PIB", "Investissements directs étrangers nets entrants.", "Attractivité et relocalisations (friend-shoring).",
  "% PIB", "~200 pays", "1970+", A, "FMI BOP via Banque mondiale", "worldbank", "BX.KLT.DINV.WD.GD.ZS", "Flux de transit (paradis fiscaux).", "Annuelle", 4, 5, 2, 3)
I("usd_reserve_share", 8, "Part du dollar dans les réserves de change", "Réserves allouées en USD / réserves allouées totales.", "Diversification monétaire, dédollarisation.",
  "%", "Mondial", "1999+", Q, "FMI, COFER", "imf_sdmx", "COFER (à confirmer)", "Composition non allouée pour certains pays.", "Trimestrielle", 5, 4, 2, 4)
I("cb_gold_share", 8, "Or dans les réserves des banques centrales", "Part de l'or dans les réserves totales.", "Défiance envers les actifs de réserve exposés aux sanctions.",
  "%", "~100 pays", "2000+", Q, "FMI IFS ; World Gold Council", "imf_sdmx", "IFS (à confirmer)", "Valorisation au prix de marché.", "Trimestrielle", 4, 3, 2, 3)
I("swf_assets", 8, "Actifs des fonds souverains", "Actifs sous gestion des fonds souverains.", "Puissance financière des États pétroliers et asiatiques.",
  "Md USD", "~100 fonds", "2007+", A, "IFSWF / SWF Institute", "paid", "Rapports (partiellement payants)", "Opacité.", "Annuelle", 3, 2, 1, 2)
I("supply_chain_pressure", 8, "Pression sur les chaînes d'approvisionnement (GSCPI)", "Indice composite de la Fed de New York.", "Chocs d'offre et inflation importée.",
  "Écart-type", "Mondial", "1997+", M, "Fed de New York", "file", "gscpi_data.xlsx", "Pas d'API.", "Mensuelle", 3, 4, 3, 3)
I("capital_controls", 8, "Indice de contrôles des capitaux", "Restrictions sur les flux de capitaux (entrées/sorties).", "Fragmentation financière.",
  "Indice 0-1", "~100 pays", "1995-2021", A, "Fernández, Klein, Rebucci, Schindler & Uribe", "file", "Fichier des auteurs", "Mise à jour irrégulière.", "Irrégulière", 3, 2, 2, 3)

# ---------------------------------------------------------------- 9. Énergie
I("brent_price", 9, "Prix du Brent", "Prix spot du pétrole Brent.", "Choc d'offre majeur : inflation, termes de l'échange, géopolitique.",
  "USD/baril", "Mondial", "1987+", D, "EIA via FRED", "fred", "DCOILBRENTEU", "—", "Quotidienne", 5, 5, 3, 5)
I("wti_price", 9, "Prix du WTI", "Prix spot du pétrole WTI.", "Référence américaine.",
  "USD/baril", "États-Unis", "1986+", D, "EIA via FRED", "fred", "DCOILWTICO", "Écarts de logistique (Cushing).", "Quotidienne", 3, 5, 2, 5)
I("commodity_index", 9, "Indice des prix des matières premières (FMI)", "Indice composite PCPS.", "Cycle des matières premières et pays exportateurs.",
  "Indice 2016=100", "Mondial", "1992+", M, "FMI, Primary Commodity Prices", "imf_sdmx", "PCPS/M.W00.PALLFNF.IX (à confirmer)", "Pondérations fixes.", "Mensuelle", 4, 4, 3, 4)
I("natgas_eu", 9, "Prix du gaz en Europe", "Prix du gaz naturel européen.", "Choc énergétique européen (2022).",
  "USD/MMBtu", "Europe", "1960+ (mensuel)", M, "Banque mondiale, Pink Sheet", "file", "CMO-Historical-Data-Monthly.xlsx", "Pas d'API ; fichier mensuel.", "Mensuelle", 4, 4, 3, 4)
I("gold_price", 9, "Prix de l'or", "Prix de l'once d'or.", "Valeur refuge, dédollarisation.",
  "USD/once", "Mondial", "1960+", M, "Banque mondiale, Pink Sheet", "file", "CMO-Historical-Data-Monthly.xlsx", "Moyenne mensuelle.", "Mensuelle", 4, 4, 2, 5)
I("energy_import_dependency", 9, "Dépendance énergétique", "Importations nettes d'énergie / consommation.", "Vulnérabilité aux chocs de prix.",
  "% consommation", "~170 pays", "1960-2015+", A, "AIE via Banque mondiale", "worldbank", "EG.IMP.CONS.ZS", "Série interrompue pour certains pays.", "Annuelle", 4, 3, 2, 4)
I("energy_intensity", 9, "Intensité énergétique", "Énergie primaire / PIB (PPA).", "Sensibilité économique aux prix de l'énergie.",
  "MJ / USD PPA", "~190 pays", "1990+", A, "Banque mondiale, SE4ALL", "worldbank", "EG.EGY.PRIM.PP.KD", "Délais.", "Annuelle", 3, 4, 1, 4)
I("oil_rents_gdp", 9, "Rentes pétrolières / PIB", "Valeur de la production pétrolière moins coûts.", "Dépendance aux hydrocarbures des pays du Golfe.",
  "% PIB", "~190 pays", "1970+", A, "Banque mondiale", "worldbank", "NY.GDP.PETR.RT.ZS", "Coûts estimés.", "Annuelle", 4, 4, 2, 4)
I("resource_rents_gdp", 9, "Rentes des ressources naturelles / PIB", "Somme des rentes (pétrole, gaz, minerais, forêts).", "Exposition aux cycles des matières premières.",
  "% PIB", "~190 pays", "1970+", A, "Banque mondiale", "worldbank", "NY.GDP.TOTL.RT.ZS", "Idem.", "Annuelle", 3, 4, 2, 4)
I("renewable_share", 9, "Part des renouvelables", "Énergies renouvelables / consommation finale.", "Avancement de la transition.",
  "%", "~190 pays", "1990+", A, "Banque mondiale, SE4ALL", "worldbank", "EG.FEC.RNEW.ZS", "Inclut la biomasse traditionnelle.", "Annuelle", 3, 4, 1, 4)
I("co2_per_gdp", 9, "Émissions de CO₂ / PIB", "Intensité carbone de l'économie.", "Exposition au risque de transition.",
  "kg / USD PPA", "~200 pays", "1960+", A, "Global Carbon Project via OWID (GitHub)", "github_owid", "owid/co2-data : co2_per_gdp", "Données retraitées par OWID.", "Annuelle", 3, 5, 1, 4)
I("critical_minerals_hhi", 9, "Concentration du raffinage des minerais critiques", "Part du premier pays dans le raffinage (lithium, cobalt, terres rares).", "Dépendance stratégique (Chine).",
  "%", "Mondial", "2020+", A, "AIE, Global Critical Minerals Outlook", "file", "Annexes AIE", "Séries courtes.", "Annuelle", 4, 2, 1, 2)
I("eu_carbon_price", 9, "Prix du carbone (EU ETS)", "Prix du quota d'émission européen.", "Coût de la transition, recettes publiques.",
  "EUR/tCO₂", "UE", "2005+", D, "ICAP / Ember", "file", "Fichiers ICAP", "Pas d'API officielle libre.", "Quotidienne", 3, 3, 1, 3)
I("climate_losses", 9, "Pertes économiques des catastrophes naturelles", "Pertes totales et assurées liées aux événements climatiques.", "Risque physique et assurabilité.",
  "Md USD", "Mondial", "1980+", A, "EM-DAT (UCLouvain) ; Munich Re", "file", "EM-DAT (inscription)", "Sous-déclaration des pertes non assurées.", "Annuelle", 4, 3, 1, 3)

# ---------------------------------------------------------------- 10. Souverain & externe
I("current_account_gdp", 10, "Solde courant / PIB", "Balance des transactions courantes.", "Déficits persistants = dépendance aux financements étrangers.",
  "% PIB", "~190 pays", "1980+", A, "FMI, WEO", "imf_datamapper", "BCA_NGDPD", "Asymétries mondiales.", "Avril / octobre", 5, 5, 4, 4)
I("external_debt_gni", 10, "Dette extérieure / RNB", "Dette extérieure totale (publique et privée).", "Solvabilité externe des pays émergents.",
  "% RNB", "~120 PRFI", "1970+", A, "Banque mondiale, International Debt Statistics", "worldbank", "DT.DOD.DECT.GN.ZS", "Pays à revenu faible et intermédiaire uniquement.", "Annuelle (décembre)", 5, 4, 4, 4)
I("st_debt_reserves", 10, "Dette extérieure à court terme / réserves", "Dette à moins d'un an / réserves de change.", "Règle de Greenspan-Guidotti : > 100 % = vulnérable.",
  "%", "~120 PRFI", "1970+", A, "Banque mondiale, IDS", "worldbank", "DT.DOD.DSTC.IR.ZS", "Idem.", "Annuelle", 5, 4, 5, 4)
I("debt_service_exports", 10, "Service de la dette extérieure / exportations", "Paiements d'intérêts et de principal / exportations.", "Capacité de paiement en devises.",
  "% exportations", "~120 PRFI", "1970+", A, "Banque mondiale, IDS", "worldbank", "DT.TDS.DECT.EX.ZS", "Idem.", "Annuelle", 5, 4, 4, 4)
I("reserves_months_imports", 10, "Réserves en mois d'importations", "Réserves totales / importations mensuelles.", "Coussin de liquidité externe.",
  "Mois", "~170 pays", "1960+", A, "Banque mondiale", "worldbank", "FI.RES.TOTL.MO", "Ne tient pas compte des dettes.", "Annuelle", 4, 5, 4, 4)
I("reserves_gdp", 10, "Réserves / PIB", "Réserves de change (hors or) en % du PIB.", "Autoassurance ; prédicteur des crises de change (Frankel & Saravelos 2012).",
  "% PIB", "~170 pays", "1960+", A, "FMI IFS / Banque mondiale", "worldbank", "FI.RES.XGLD.CD / NY.GDP.MKTP.CD", "Valorisation en USD.", "Annuelle", 4, 5, 5, 4,
  f="réserves_hors_or / PIB_nominal_USD")
I("niip_gdp", 10, "Position extérieure nette / PIB", "Actifs moins passifs extérieurs.", "Dépendance structurelle aux capitaux étrangers.",
  "% PIB", "~170 pays", "1970+", A, "Lane & Milesi-Ferretti, External Wealth of Nations ; FMI IIP", "file", "EWN dataset", "Valorisations hétérogènes.", "Annuelle", 4, 3, 3, 4)
I("reer_gap", 10, "Écart du taux de change effectif réel", "Écart du TCER à sa moyenne sur 10 ans.", "Surévaluation → crises de change.",
  "%", "~60 pays", "1994+", M, "BIS, Effective exchange rates", "bis", "WS_EER/M.R.B.{CC}", "Choix de la référence.", "Mensuelle", 4, 4, 4, 4, f="100 × (TCER / moyenne_10a − 1)")
I("fx_depreciation", 10, "Dépréciation annuelle de la monnaie", "Variation annuelle du taux de change contre USD.", "Définition des crises de change (L&V : ≥ 30 %).",
  "%", "~190 pays", "1960+", A, "Banque mondiale / FMI", "worldbank", "PA.NUS.FCRF", "Taux officiels parfois fictifs (marchés parallèles).", "Annuelle", 4, 5, 3, 4, f="100 × (e(t)/e(t−1) − 1)")
I("gross_financing_needs", 10, "Besoin de financement brut de l'État", "Déficit + dette arrivant à échéance dans l'année.", "Risque de refinancement : > 15 % du PIB (émergents) ou > 20 % (avancés) selon le FMI.",
  "% PIB", "~80 pays", "2010+", A, "FMI, Fiscal Monitor", "file", "Tableaux statistiques du Fiscal Monitor", "Pas d'API.", "Semestrielle", 5, 2, 4, 3)
I("sovereign_rating", 10, "Note souveraine", "Note de crédit à long terme en devises.", "Coût d'emprunt et éligibilité des investisseurs.",
  "Échelle numérique", "~140 pays", "1980+", "Événementielle", "S&P, Moody's, Fitch", "paid", "Données des agences (licence)", "Licence restrictive ; notes procycliques.", "Continue", 3, 1, 2, 3)
I("sovereign_cds", 10, "CDS souverain à 5 ans", "Prime d'assurance contre le défaut.", "Signal de marché le plus rapide.",
  "points de base", "~70 pays", "2004+", D, "Fournisseurs de marché", "paid", "Bloomberg / LSEG (payant)", "Payant ; liquidité faible pour certains pays.", "Quotidienne", 4, 1, 4, 3)
I("embi_spread", 10, "Spread souverain émergent (EMBI)", "Écart des obligations souveraines en USD.", "Accès au marché des émergents.",
  "points de base", "~70 pays", "1993+", D, "J.P. Morgan", "paid", "EMBI (licence)", "Payant.", "Quotidienne", 4, 1, 4, 3)
I("imf_program", 10, "Programme FMI en cours", "Présence d'un accord de financement FMI.", "Marqueur de détresse financière externe.",
  "0/1", "~190 pays", "1952+", A, "FMI, MONA ; Lending arrangements", "file", "MONA database", "Indicateur de réponse, pas de vulnérabilité.", "Continue", 3, 4, 2, 4)
I("sovereign_default", 10, "Défaut souverain (Banque du Canada / Banque d'Angleterre)", "Montants en défaut par créancier.", "Variable cible des crises de dette souveraine.",
  "Md USD / 0-1", "~150 pays", "1960+", A, "BoC-BoE Sovereign Default Database", "file", "Fichier Excel BoC", "Mise à jour annuelle.", "Annuelle", 5, 3, 5, 4)
I("nominal_gdp_growth", 10, "Croissance du PIB nominal", "Variation annuelle du PIB en monnaie nationale.", "Terme g de l'identité de la dette.",
  "% a/a", "~190 pays", "1980+", A, "FMI, WEO", "imf_datamapper", "NGDP (calcul) / NGDP_RPCH + PCPIPCH", "Révisions.", "Avril / octobre", 5, 5, 3, 4, f="100 × (PIB_nominal(t)/PIB_nominal(t−1) − 1)")
I("real_gdp_growth", 10, "Croissance du PIB réel", "Variation annuelle du PIB en volume.", "Cycle et dénominateur de tous les ratios.",
  "% a/a", "~190 pays", "1980+", A, "FMI, WEO", "imf_datamapper", "NGDP_RPCH", "Révisions importantes.", "Avril / octobre", 5, 5, 3, 4)
I("gdp_per_capita_ppp", 10, "PIB par habitant (PPA)", "PIB par habitant en dollars internationaux.", "Niveau de vie et convergence.",
  "USD PPA", "~190 pays", "1980+", A, "FMI, WEO", "imf_datamapper", "PPPPC", "Révisions des PPA (ICP).", "Avril / octobre", 4, 5, 1, 4)
I("gdp_share_world_ppp", 10, "Part du PIB mondial (PPA)", "PIB national / PIB mondial en PPA.", "Déplacement du centre de gravité économique.",
  "%", "~190 pays", "1980+", A, "FMI, WEO", "imf_datamapper", "PPPSH", "Révisions PPA.", "Avril / octobre", 5, 5, 1, 4)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent
    cat = sorted(CAT, key=lambda x: (x["family"], -x["priority"]))
    ids = [c["id"] for c in cat]
    assert len(ids) == len(set(ids)), "identifiants en double"
    (root / "indicators.yaml").write_text(yaml.safe_dump(cat, allow_unicode=True, sort_keys=False), encoding="utf-8")
    out = ["# Catalogue des indicateurs macro-financiers\n",
           f"{len(cat)} indicateurs, 10 familles. Généré par `research/build_catalogue.py` (source de vérité : `research/indicators.yaml`).\n",
           "Priorité = 0,35 × pertinence + 0,25 × valeur prédictive + 0,25 × disponibilité + 0,15 × comparabilité (notes 1-5).",
           "Les connecteurs `paid` et `file` ne sont jamais appelés automatiquement ; un code marqué « à confirmer » est vérifié à la première ingestion.\n"]
    for fam, fname in FAMILIES.items():
        rows = [c for c in cat if c["family"] == fam]
        out.append(f"\n## {fam}. {fname} ({len(rows)})\n")
        for c in rows:
            s = c["scores"]
            out.append(f"### `{c['id']}` — {c['name']}  ·  priorité {c['priority']}\n")
            out.append(f"- **Définition** : {c['definition']}\n- **Interprétation** : {c['interpretation']}\n- **Formule** : {c['formula']}\n"
                       f"- **Unité** : {c['unit']} · **Couverture** : {c['coverage']} · **Historique** : {c['history']} · **Fréquence** : {c['frequency']}\n"
                       f"- **Source primaire** : {c['primary_source']} · **Accès** : `{c['retrieval']['connector']}` / `{c['retrieval']['code']}`\n"
                       f"- **Limites** : {c['limitations']}\n- **Mise à jour** : {c['update_frequency']}\n"
                       f"- **Notes** : pertinence {s['relevance']}, disponibilité {s['availability']}, prédictif {s['predictive']}, comparabilité {s['comparability']}\n")
    (root.parent / "docs" / "02_catalogue_indicateurs.md").write_text("\n".join(out), encoding="utf-8")
    by_fam = {FAMILIES[f]: sum(c["family"] == f for c in cat) for f in FAMILIES}
    print(len(cat), by_fam)


if __name__ == "__main__":
    main()
