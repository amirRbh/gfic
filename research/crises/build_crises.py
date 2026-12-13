"""Atlas des crises financières 1980-2026 du GFIC.

Classification (on ne transforme pas chaque correction en crise systémique) :
  systemic_crisis      : crise systémique au sens de Laeven & Valencia (2018) ou équivalent (pertes bancaires
                         importantes + interventions publiques massives), ou défaut souverain
  non_systemic_crisis  : crise réelle mais circonscrite (une institution, un segment, sans intervention systémique)
  market_stress        : épisode de stress de marché sans crise bancaire, souveraine ou de change

Statut des chiffres (champ metrics.status) :
  lv2026_verified : pertes de production / coûts budgétaires remplacés automatiquement par la table A1 de
                    Laeven & Valencia (2026), IMF WP/2026/094 (research/crises/lv_1970_2025.csv)
  lv2018_recalled : saisi de mémoire et absent de la table A1 (non vérifié)
  market_recalled : baisse maximale d'un indice boursier, à contrôler contre la série de prix
  reported        : chiffre rapporté par une source citée dans `sources`
Les champs narratifs A-L sont des synthèses analytiques fondées sur les sources citées.
"""
from __future__ import annotations
import pathlib, yaml

CRISES: list[dict] = []
FIELDS = ["pre", "debt", "policy", "valuation", "banks", "trigger", "transmission", "contagion", "response",
          "consequences", "distribution", "lessons"]
LABELS = dict(pre="A_conditions_pre_crise", debt="B_dette_levier", policy="C_environnement_monetaire_budgetaire",
              valuation="D_valorisations", banks="E_vulnerabilites_bancaires", trigger="F_declencheur",
              transmission="G_mecanismes_transmission", contagion="H_contagion_internationale",
              response="I_reponses_publiques", consequences="J_consequences", distribution="K_repartition_pertes_gains",
              lessons="L_lecons_surveillance")


def C(id, name, start, end, countries, region, types, cls, *, lv=None, loss=None, fiscal=None, dd=None, dd_index=None,
      mstatus=None, tags_trigger=(), tags_transmission=(), sectors=(), sources=(), **text):
    assert set(text) == set(FIELDS), f"{id}: champs manquants {set(FIELDS) - set(text)}"
    CRISES.append(dict(
        id=id, name=name, start_year=start, end_year=end, countries=list(countries), region=region,
        types=list(types), classification=cls, laeven_valencia=lv,
        metrics=dict(output_loss_pct_gdp=loss, fiscal_cost_pct_gdp=fiscal, equity_drawdown_pct=dd,
                     equity_index=dd_index, status=mstatus),
        triggers=list(tags_trigger), transmission=list(tags_transmission), sectors=list(sectors),
        sources=list(sources), **{LABELS[k]: v for k, v in text.items()}))


LV = "Laeven & Valencia (2018), IMF WP/18/206"
RR = "Reinhart & Rogoff (2009), This Time Is Different"

C("volcker_1980", "Désinflation Volcker et double récession américaine", 1980, 1982, ["USA"], "Amérique du Nord",
  ["inflation", "taux"], "market_stress", dd=-27, dd_index="S&P 500 (1980-82)", mstatus="market_recalled",
  tags_trigger=["resserrement monétaire"], tags_transmission=["taux", "récession"], sectors=["banques", "immobilier"],
  sources=["Federal Reserve History, The Great Inflation", "NBER Business Cycle Dating"],
  pre="Inflation à deux chiffres après les chocs pétroliers de 1973 et 1979.",
  debt="Dette publique encore modérée ; endettement des pays émergents en dollars à taux variable.",
  policy="La Fed cible les agrégats monétaires ; le taux des fonds fédéraux dépasse 19 % en 1981.",
  valuation="Actions à faibles multiples, obligations en forte baisse.",
  banks="Caisses d'épargne prises en ciseau (prêts à taux fixe, dépôts plafonnés).",
  trigger="Hausse brutale des taux pour casser l'inflation.",
  transmission="Récessions de 1980 et 1981-82, chômage à 10,8 %.",
  contagion="Hausse du dollar et des taux réels transmise aux emprunteurs en dollars d'Amérique latine.",
  response="Maintien de la politique restrictive puis assouplissement à partir de l'été 1982.",
  consequences="Désinflation durable et début d'un cycle de baisse des taux de quarante ans.",
  distribution="Pertes pour les emprunteurs à taux variable et les industries exportatrices ; gains pour les épargnants en titres indexés sur les taux courts.",
  lessons="Surveiller la sensibilité des emprunteurs étrangers en dollars au cycle de la Fed.")

C("chile_1981", "Crise bancaire chilienne", 1981, 1985, ["CHL"], "Amérique latine", ["bancaire", "change"], "systemic_crisis",
  lv={"banking": 1981, "currency": 1982, "sovereign": 1983}, tags_trigger=["fin d'un ancrage de change"],
  tags_transmission=["bilans en devises"], sectors=["banques", "conglomérats"], sources=[LV, "Díaz-Alejandro (1985), Good-bye financial repression, hello financial crash"],
  pre="Libéralisation financière rapide après 1975 et ancrage du peso au dollar en 1979.",
  debt="Explosion du crédit en dollars aux conglomérats liés aux banques.",
  policy="Ancrage fixe et taux réels élevés ; supervision bancaire faible.",
  valuation="Surévaluation réelle du peso.",
  banks="Prêts croisés aux groupes propriétaires des banques.",
  trigger="Hausse des taux américains et chute du prix du cuivre, puis dévaluation de 1982.",
  transmission="Faillite des conglomérats, intervention de la majorité du système bancaire.",
  contagion="Partie de la crise de la dette latino-américaine.",
  response="Prise de contrôle des banques par l'État, rachat de créances douteuses par la banque centrale.",
  consequences="PIB en chute de plus de 13 % en 1982.",
  distribution="Coût budgétaire porté par les contribuables ; actionnaires des conglomérats éliminés.",
  lessons="Prêts connectés et crédit en devises sous ancrage fixe : combinaison à haut risque.")

C("latam_debt_1982", "Crise de la dette latino-américaine", 1982, 1989,
  ["MEX", "BRA", "ARG", "VEN", "PER", "CHL", "BOL", "ECU"], "Amérique latine", ["souveraine", "change", "bancaire"], "systemic_crisis",
  lv={"sovereign": 1982}, tags_trigger=["hausse des taux US", "baisse des matières premières"],
  tags_transmission=["arrêt des financements", "bilans bancaires du Nord"], sectors=["souverains", "banques internationales"],
  sources=[LV, RR, "FDIC (1997), History of the Eighties, ch. 5"],
  pre="Recyclage des pétrodollars par les banques internationales vers les États latino-américains.",
  debt="Dette extérieure de la région multipliée par plus de quatre entre 1975 et 1982, en prêts syndiqués à taux variable.",
  policy="Taux américains au plus haut, dollar fort.",
  valuation="Prix des matières premières en baisse après 1980.",
  banks="Les grandes banques américaines détenaient des créances latino-américaines supérieures à leurs fonds propres.",
  trigger="Moratoire mexicain d'août 1982.",
  transmission="Arrêt des prêts nouveaux, ajustements récessifs, inflation et dévaluations.",
  contagion="Extension à la quasi-totalité de la région et aux pays débiteurs d'Afrique et d'Europe de l'Est.",
  response="Rééchelonnements sous programmes FMI (plan Baker 1985), puis réduction de dette par le plan Brady (1989).",
  consequences="« Décennie perdue » : stagnation du revenu par habitant dans les années 1980.",
  distribution="Pertes concentrées sur les populations des pays débiteurs ; les banques créancières ont étalé leurs pertes grâce à la tolérance réglementaire.",
  lessons="Dette souveraine en devises à taux variable et concentration des créances bancaires.")

C("argentina_1980", "Crise bancaire argentine", 1980, 1982, ["ARG"], "Amérique latine", ["bancaire", "change"], "systemic_crisis",
  lv={"banking": 1980, "currency": 1981, "sovereign": 1982}, tags_trigger=["fin de la tablita"], tags_transmission=["faillites bancaires"],
  sectors=["banques"], sources=[LV],
  pre="Libéralisation financière de 1977 et calendrier de dévaluation préannoncé (tablita).",
  debt="Endettement rapide en dollars des entreprises.", policy="Taux réels élevés, garantie des dépôts généreuse.",
  valuation="Peso surévalué.", banks="Expansion rapide de nouvelles banques peu capitalisées.",
  trigger="Faillite du Banco de Intercambio Regional (mars 1980).", transmission="Ruées bancaires, liquidations d'établissements.",
  contagion="Prélude à la crise régionale de 1982.", response="Liquidation de banques, garantie des dépôts par la banque centrale.",
  consequences="Abandon de la tablita en 1981 et forte dévaluation.",
  distribution="Garantie des dépôts financée par l'émission monétaire, donc par l'inflation.",
  lessons="Garantie des dépôts sans supervision = risque moral.")

C("continental_1984", "Sauvetage de Continental Illinois", 1984, 1984, ["USA"], "Amérique du Nord", ["bancaire"], "non_systemic_crisis",
  tags_trigger=["pertes sur prêts énergétiques"], tags_transmission=["retrait des financements de gros"], sectors=["banques"],
  sources=["FDIC (1997), History of the Eighties, ch. 7"],
  pre="7e banque américaine, financée majoritairement par des dépôts de gros non assurés.",
  debt="Expansion agressive des prêts au secteur pétrolier.", policy="Taux élevés.", valuation="Chute des prix du pétrole.",
  banks="Créances achetées à Penn Square Bank, faillie en 1982.", trigger="Rumeurs de faillite en mai 1984.",
  transmission="Ruée électronique des déposants institutionnels.", contagion="Limitée.",
  response="Garantie de tous les créanciers par la FDIC et nationalisation de fait.",
  consequences="Naissance de la doctrine « too big to fail ».",
  distribution="Créanciers non assurés protégés ; actionnaires quasi éliminés.",
  lessons="Le financement de gros est plus volatil que les dépôts assurés.")

C("us_sl_1986", "Crise des caisses d'épargne (Savings & Loans)", 1986, 1995, ["USA"], "Amérique du Nord", ["bancaire", "immobilier"], "systemic_crisis",
  lv={"banking": 1988}, fiscal=3.7, loss=0, mstatus="lv2018_recalled",
  tags_trigger=["déréglementation", "chute de l'immobilier régional"], tags_transmission=["faillites de caisses"],
  sectors=["caisses d'épargne", "immobilier commercial"], sources=[LV, "FDIC (1997), History of the Eighties"],
  pre="Caisses spécialisées dans le crédit immobilier à taux fixe, déjà insolvables en valeur de marché après 1980.",
  debt="Prise de risque accrue après la déréglementation de 1982.", policy="Tolérance réglementaire (forbearance).",
  valuation="Bulle de l'immobilier commercial au Texas et dans le Sud-Ouest.", banks="Plus de 1 000 caisses en faillite.",
  trigger="Chute du pétrole (1986) et de l'immobilier régional.", transmission="Pertes en chaîne et épuisement du fonds de garantie FSLIC.",
  contagion="Faible.", response="Resolution Trust Corporation (1989) pour liquider les actifs.",
  consequences="Coût public de l'ordre de 3 à 4 % du PIB.", distribution="Contribuables ; acheteurs d'actifs décotés gagnants.",
  lessons="Retarder la reconnaissance des pertes augmente leur coût final.")

C("black_monday_1987", "Krach d'octobre 1987 (Black Monday)", 1987, 1987, ["USA", "GBR", "JPN", "HKG", "AUS"], "Mondial",
  ["marché"], "market_stress", dd=-33.5, dd_index="S&P 500 (août-déc. 1987)", mstatus="market_recalled",
  tags_trigger=["stratégies d'assurance de portefeuille"], tags_transmission=["ventes mécaniques"], sectors=["marchés actions"],
  sources=["Brady Commission (1988), Report of the Presidential Task Force on Market Mechanisms"],
  pre="Hausse de plus de 40 % des actions américaines depuis janvier 1987.", debt="Pas de levier systémique identifié.",
  policy="Hausse des taux et tensions sur le dollar après les accords du Louvre.", valuation="Valorisations élevées.",
  banks="Faible exposition bancaire.", trigger="Baisse du 19 octobre (−22,6 % pour le Dow Jones en une séance).",
  transmission="Ventes automatiques des programmes d'assurance de portefeuille.",
  contagion="Baisses simultanées sur toutes les grandes places.",
  response="La Fed annonce qu'elle fournira la liquidité nécessaire.", consequences="Pas de récession ; marché revenu à son niveau en 1989.",
  distribution="Pertes de marché temporaires.", lessons="Les stratégies procycliques peuvent créer un krach sans choc fondamental.")

C("norway_1991", "Crise bancaire norvégienne", 1991, 1993, ["NOR"], "Europe du Nord", ["bancaire"], "systemic_crisis",
  lv={"banking": 1991}, tags_trigger=["choc pétrolier inverse", "chute immobilière"], tags_transmission=["pertes sur crédits"],
  sectors=["banques"], sources=[LV, "Norges Bank (2004), The Norwegian Banking Crisis"],
  pre="Libéralisation du crédit au milieu des années 1980.", debt="Boom du crédit immobilier.",
  policy="Taux élevés pour défendre la couronne.", valuation="Bulle immobilière.", banks="Pertes concentrées sur les grandes banques commerciales.",
  trigger="Chute du pétrole de 1986 puis effondrement immobilier.", transmission="Pertes sur crédits, nationalisations.",
  contagion="Faisait partie de la vague nordique.", response="Nationalisation des trois plus grandes banques, actionnaires éliminés.",
  consequences="Restructuration rapide et rentable pour l'État à terme.",
  distribution="Actionnaires éliminés plutôt que contribuables.", lessons="Résolution rapide : coût final faible.")

C("sweden_1991", "Crise bancaire suédoise", 1991, 1995, ["SWE"], "Europe du Nord", ["bancaire", "change", "immobilier"], "systemic_crisis",
  lv={"banking": 1991, "currency": 1993}, loss=33, fiscal=3.6, mstatus="lv2018_recalled",
  tags_trigger=["hausse des taux", "chute immobilière"], tags_transmission=["pertes sur crédits"], sectors=["banques", "immobilier"],
  sources=[LV, "Englund (1999), The Swedish banking crisis"],
  pre="Déréglementation du crédit en 1985.", debt="Crédit immobilier et commercial en forte hausse.",
  policy="Couronne ancrée à l'écu ; hausse du taux marginal à 500 % en septembre 1992.", valuation="Bulle immobilière.",
  banks="Pertes de crédit de l'ordre de 12 % du PIB.", trigger="Hausse des taux réels et réforme fiscale.",
  transmission="Pertes sur l'immobilier commercial, faillite de banques.", contagion="Crise du SME de 1992.",
  response="Garantie générale des créanciers, structures de défaisance (Securum, Retriva).",
  consequences="Abandon de l'ancrage, récession de trois ans.", distribution="Contribuables partiellement remboursés par la revente des actifs.",
  lessons="Le « modèle suédois » de bad bank devient une référence.")

C("finland_1991", "Crise bancaire finlandaise", 1991, 1995, ["FIN"], "Europe du Nord", ["bancaire", "change"], "systemic_crisis",
  lv={"banking": 1991, "currency": 1993}, loss=70, fiscal=12.8, mstatus="lv2018_recalled",
  tags_trigger=["effondrement des exportations vers l'URSS"], tags_transmission=["pertes sur crédits"], sectors=["banques"],
  sources=[LV, "Honkapohja (2009), The 1990's financial crises in Nordic countries"],
  pre="Libéralisation financière et boom du crédit en devises.", debt="Crédit en devises aux ménages et entreprises.",
  policy="Ancrage du mark finlandais.", valuation="Bulle immobilière et boursière.", banks="Caisses d'épargne surexposées.",
  trigger="Effondrement du commerce avec l'URSS en 1991.", transmission="Dévaluation de 1991-92 qui gonfle les dettes en devises.",
  contagion="Vague nordique.", response="Garantie des banques, fusion des caisses d'épargne.",
  consequences="PIB en baisse d'environ 10 % entre 1990 et 1993, chômage proche de 17 %.",
  distribution="Chômage concentré sur les jeunes et l'industrie.", lessons="Crédit en devises et choc externe : combinaison destructrice.")

C("japan_bubble_1990", "Éclatement de la bulle japonaise", 1990, 1996, ["JPN"], "Asie de l'Est", ["actifs", "immobilier"], "non_systemic_crisis",
  dd=-80, dd_index="Nikkei 225 (1989-2003)", mstatus="market_recalled",
  tags_trigger=["resserrement monétaire"], tags_transmission=["effet richesse", "garanties immobilières"], sectors=["immobilier", "banques"],
  sources=["Okina, Shirakawa & Shiratsuka (2001), The Asset Price Bubble and Monetary Policy"],
  pre="Accords du Plaza (1985) et assouplissement monétaire.", debt="Crédit garanti par l'immobilier.",
  policy="Banque du Japon relève son taux de 2,5 % à 6 % en 1989-90.", valuation="Nikkei à près de 39 000 points fin 1989.",
  banks="Prêts massifs aux promoteurs et non-banques (jusen).", trigger="Hausse des taux et plafonnement du crédit immobilier (1990).",
  transmission="Chute des prix des terrains sur quinze ans.", contagion="Faible à l'époque.",
  response="Report de la reconnaissance des pertes.", consequences="Stagnation, déflation, crise bancaire de 1997.",
  distribution="Patrimoine des ménages et des entreprises amputé ; épargnants touchés par des taux nuls.",
  lessons="Bulles financées par le crédit = conséquences longues.")

C("japan_banking_1997", "Crise bancaire japonaise", 1997, 2001, ["JPN"], "Asie de l'Est", ["bancaire"], "systemic_crisis",
  lv={"banking": 1997}, loss=45, fiscal=14, mstatus="lv2018_recalled",
  tags_trigger=["faillites de grandes institutions"], tags_transmission=["crise du crédit"], sectors=["banques", "assureurs"],
  sources=[LV, "Hoshi & Kashyap (2004), Japan's Financial Crisis and Economic Stagnation"],
  pre="Créances douteuses non reconnues depuis 1991.", debt="Entreprises zombies maintenues par les banques.",
  policy="Taux proches de zéro, hausse de la TVA en 1997.", valuation="Immobilier toujours en baisse.",
  banks="Insuffisance massive de fonds propres.", trigger="Faillites de Sanyo Securities, Hokkaido Takushoku et Yamaichi (novembre 1997).",
  transmission="Prime « Japon » sur le financement interbancaire, contraction du crédit.", contagion="Coïncide avec la crise asiatique.",
  response="Recapitalisations publiques (1998, 1999), nationalisation de LTCB et NCB.",
  consequences="Décennie perdue prolongée, taux zéro puis QE (2001).", distribution="Contribuables, épargnants.",
  lessons="Le coût de l'attente ; nécessité d'un régime de résolution.")

C("erm_1992", "Crise du Système monétaire européen", 1992, 1993, ["GBR", "ITA", "SWE", "ESP", "FRA", "IRL"], "Europe",
  ["change"], "systemic_crisis", tags_trigger=["attaques spéculatives"], tags_transmission=["taux", "réserves"], sectors=["devises"],
  sources=[LV, "Eichengreen & Wyplosz (1993), The Unstable EMS"],
  pre="Taux élevés en Allemagne après la réunification.", debt="Hétérogène.",
  policy="Ancrages au mark incompatibles avec les cycles nationaux.", valuation="Lire et livre surévaluées.",
  banks="Banques nordiques déjà en crise.", trigger="Référendum danois et attaques de septembre 1992.",
  transmission="Hausses de taux défensives, épuisement des réserves.", contagion="Livre, lire, peseta, couronnes, puis franc en 1993.",
  response="Sortie de la livre et de la lire (« mercredi noir »), élargissement des marges à ±15 % en 1993.",
  consequences="Reprise au Royaume-Uni après la sortie.", distribution="Gains pour les fonds spéculatifs, pertes de réserves pour les banques centrales.",
  lessons="Un ancrage sans convergence des politiques est vulnérable.")

C("bond_massacre_1994", "Krach obligataire de 1994", 1994, 1994, ["USA", "DEU", "GBR", "FRA"], "Mondial", ["marché", "taux"], "market_stress",
  tags_trigger=["hausse surprise des taux de la Fed"], tags_transmission=["levier obligataire"], sectors=["obligations", "fonds"],
  sources=["Borio & McCauley (1996), BIS Economic Papers 44"],
  pre="Taux bas en 1993 et positions à levier sur les obligations.", debt="Levier des fonds spéculatifs.",
  policy="La Fed relève ses taux de 3 % à 6 % en 1994.", valuation="Obligations chères.", banks="Pertes de trading.",
  trigger="Hausse de février 1994.", transmission="Désendettement des fonds, hausse des taux longs mondiaux.",
  contagion="Marchés obligataires européens ; Mexique.", response="Aucune intervention spécifique.",
  consequences="Faillite du comté d'Orange (décembre 1994).", distribution="Investisseurs à levier.", lessons="La duration à levier transmet les chocs de taux.")

C("mexico_1994", "Crise tequila (Mexique)", 1994, 1996, ["MEX"], "Amérique latine", ["change", "bancaire"], "systemic_crisis",
  lv={"banking": 1994, "currency": 1995}, loss=14, fiscal=19.3, mstatus="lv2018_recalled",
  tags_trigger=["dévaluation", "chocs politiques"], tags_transmission=["dette publique en dollars"], sectors=["banques", "souverain"],
  sources=[LV, "Sachs, Tornell & Velasco (1996), The Mexican peso crisis"],
  pre="Privatisations bancaires et boom du crédit après 1991.", debt="Tesobonos (dette publique indexée sur le dollar) à court terme.",
  policy="Bande de change étroite, hausse des taux américains.", valuation="Peso surévalué, déficit courant de 7 % du PIB.",
  banks="Crédit en forte hausse, supervision faible.", trigger="Dévaluation de décembre 1994.",
  transmission="Impossibilité de refinancer les tesobonos, crise bancaire.", contagion="Effet tequila sur l'Argentine et le Brésil.",
  response="Paquet États-Unis-FMI d'environ 50 Md USD, programme Fobaproa pour les banques.",
  consequences="PIB −6,3 % en 1995.", distribution="Coût budgétaire élevé du sauvetage bancaire.",
  lessons="Dette publique courte indexée sur le dollar = risque de liquidité souveraine.")

C("argentina_1995", "Contagion tequila en Argentine", 1995, 1995, ["ARG"], "Amérique latine", ["bancaire"], "systemic_crisis",
  lv={"banking": 1995}, tags_trigger=["contagion"], tags_transmission=["fuite des dépôts"], sectors=["banques"], sources=[LV],
  pre="Currency board (convertibilité) depuis 1991.", debt="Dépendance aux capitaux étrangers.",
  policy="Pas de prêteur en dernier ressort (currency board).", valuation="—", banks="Petites banques provinciales fragiles.",
  trigger="Contagion de la crise mexicaine.", transmission="Retrait d'environ 18 % des dépôts.", contagion="—",
  response="Fonds fiduciaires de restructuration, garantie des dépôts.", consequences="Récession en 1995.",
  distribution="Fusion ou fermeture de nombreuses petites banques.", lessons="Un currency board limite les outils de crise.")

C("thailand_1997", "Crise asiatique — Thaïlande", 1997, 2000, ["THA"], "Asie de l'Est", ["change", "bancaire"], "systemic_crisis",
  lv={"banking": 1997, "currency": 1997}, loss=109, fiscal=43.8, mstatus="lv2018_recalled",
  tags_trigger=["attaque contre le baht"], tags_transmission=["bilans en devises"], sectors=["banques", "sociétés financières", "immobilier"],
  sources=[LV, "Radelet & Sachs (1998), The East Asian Financial Crisis"],
  pre="Croissance forte, ancrage au dollar, ouverture du compte de capital (BIBF).", debt="Dette extérieure à court terme en dollars.",
  policy="Ancrage de facto au dollar, dollar en hausse après 1995.", valuation="Bulle immobilière et boursière à Bangkok.",
  banks="Sociétés financières exposées à l'immobilier.", trigger="Flottement du baht le 2 juillet 1997.",
  transmission="Dévaluation, faillites, fermeture de 56 sociétés financières.", contagion="Point de départ de la crise asiatique.",
  response="Programme FMI (août 1997), restructuration bancaire.", consequences="PIB −7,6 % en 1998.",
  distribution="Pertes massives pour les emprunteurs en dollars et les salariés.", lessons="Dette courte en devises et ancrage fixe.")

C("indonesia_1997", "Crise asiatique — Indonésie", 1997, 2001, ["IDN"], "Asie de l'Est", ["change", "bancaire", "politique"], "systemic_crisis",
  lv={"banking": 1997, "currency": 1997, "sovereign": 1999}, loss=69, fiscal=56.8, mstatus="lv2018_recalled",
  tags_trigger=["contagion"], tags_transmission=["bilans en devises", "fuite des dépôts"], sectors=["banques", "conglomérats"],
  sources=[LV, "Radelet & Sachs (1998)"],
  pre="Croissance forte, conglomérats liés au pouvoir.", debt="Dette privée externe non couverte.",
  policy="Bande de change, gouvernance faible.", valuation="—", banks="Prêts connectés, fermeture de 16 banques en novembre 1997.",
  trigger="Contagion thaïlandaise.", transmission="Roupie divisée par six, ruées bancaires.", contagion="Crise asiatique.",
  response="Programmes FMI, recapitalisation publique (IBRA).", consequences="PIB −13 % en 1998, chute de Suharto.",
  distribution="Pauvreté en forte hausse ; coût budgétaire parmi les plus élevés de la base L&V.",
  lessons="La fermeture de banques sans garantie des dépôts déclenche les ruées.")

C("korea_1997", "Crise asiatique — Corée du Sud", 1997, 1998, ["KOR"], "Asie de l'Est", ["change", "bancaire"], "systemic_crisis",
  lv={"banking": 1997, "currency": 1998}, loss=50, fiscal=31.2, mstatus="lv2018_recalled",
  tags_trigger=["contagion", "faillites de chaebols"], tags_transmission=["refinancement court terme"], sectors=["banques", "chaebols"],
  sources=[LV, "Radelet & Sachs (1998)"],
  pre="Chaebols très endettés, ouverture financière à court terme.", debt="Dette extérieure courte des banques.",
  policy="Won géré, entrée dans l'OCDE en 1996.", valuation="—", banks="Prêts aux chaebols peu rentables.",
  trigger="Faillites de Hanbo et Kia, puis contagion.", transmission="Non-renouvellement des lignes interbancaires.",
  contagion="Crise asiatique.", response="Programme FMI de 57 Md USD, rééchelonnement coordonné des prêts bancaires.",
  consequences="PIB −5,1 % en 1998, puis reprise rapide.", distribution="Restructuration des chaebols, chômage.",
  lessons="Le refinancement interbancaire court est le maillon faible.")

C("malaysia_1997", "Crise asiatique — Malaisie", 1997, 1999, ["MYS"], "Asie de l'Est", ["change", "bancaire"], "systemic_crisis",
  lv={"banking": 1997, "currency": 1998}, tags_trigger=["contagion"], tags_transmission=["marché boursier", "crédit"],
  sectors=["banques", "actions"], sources=[LV, "Kaplan & Rodrik (2001), Did the Malaysian capital controls work?"],
  pre="Boom boursier et du crédit.", debt="Crédit domestique élevé, dette externe plus faible.",
  policy="Ringgit géré.", valuation="Bourse très valorisée.", banks="Prêts pour achats d'actions.",
  trigger="Contagion thaïlandaise.", transmission="Chute boursière et des garanties.", contagion="Crise asiatique.",
  response="Contrôle des capitaux et ancrage en septembre 1998, sans programme FMI.",
  consequences="Récession en 1998 puis reprise.", distribution="—", lessons="Le contrôle des capitaux comme outil de crise reste débattu.")

C("russia_1998", "Défaut russe", 1998, 1999, ["RUS"], "Europe de l'Est", ["souveraine", "change", "bancaire"], "systemic_crisis",
  lv={"banking": 1998, "currency": 1998, "sovereign": 1998}, tags_trigger=["défaut sur la dette domestique"],
  tags_transmission=["fuite vers la qualité", "levier"], sectors=["souverain", "banques"], sources=[LV, "Kharas, Pinto & Ulatov (2001)"],
  pre="Déficits budgétaires chroniques, chute du pétrole.", debt="Dette domestique courte (GKO) très rémunérée.",
  policy="Ancrage glissant du rouble.", valuation="Rendements des GKO supérieurs à 50 %.", banks="Banques exposées aux GKO et aux contrats à terme sur le rouble.",
  trigger="Défaut et dévaluation du 17 août 1998.", transmission="Faillites bancaires, gel des contrats de change.",
  contagion="Élargissement mondial des spreads, chute de LTCM, crise brésilienne.", response="Moratoire, restructuration de la dette.",
  consequences="Rouble divisé par trois, inflation à 85 % en 1998.", distribution="Épargnants et investisseurs étrangers.",
  lessons="Un défaut d'un pays moyen peut déclencher une fuite mondiale vers la qualité.")

C("ltcm_1998", "Quasi-faillite de LTCM", 1998, 1998, ["USA"], "Mondial", ["fonds", "liquidité"], "non_systemic_crisis",
  tags_trigger=["défaut russe"], tags_transmission=["levier", "ventes forcées"], sectors=["fonds spéculatifs", "banques"],
  sources=["President's Working Group (1999), Hedge Funds, Leverage, and the Lessons of LTCM"],
  pre="Fonds de convergence de 125 Md USD d'actifs pour moins de 5 Md de capital.", debt="Levier de l'ordre de 25 fois, plus de 1 000 Md de notionnel en dérivés.",
  policy="—", valuation="Primes de liquidité très comprimées.", banks="Grandes banques contreparties.",
  trigger="Écartement des spreads après le défaut russe.", transmission="Risque de liquidation forcée de positions concentrées.",
  contagion="Marchés obligataires mondiaux.", response="Recapitalisation privée par 14 banques, coordonnée par la Fed de New York ; baisses de taux.",
  consequences="Liquidation ordonnée du fonds.", distribution="Associés et actionnaires bancaires.",
  lessons="Un acteur non bancaire peut devenir systémique par ses contreparties.")

C("brazil_1999", "Crise du real", 1999, 1999, ["BRA"], "Amérique latine", ["change"], "non_systemic_crisis",
  lv={"currency": 1999}, tags_trigger=["contagion russe"], tags_transmission=["fuite des capitaux"], sectors=["devises"], sources=[LV],
  pre="Plan Real, ancrage glissant.", debt="Dette publique indexée sur les taux courts.", policy="Taux très élevés pour défendre le real.",
  valuation="Real surévalué.", banks="Système bancaire relativement solide.", trigger="Moratoire de l'État de Minas Gerais et fuite de capitaux.",
  transmission="Flottement du real en janvier 1999.", contagion="Argentine.", response="Programme FMI, ciblage d'inflation.",
  consequences="Récession limitée.", distribution="—", lessons="Une sortie d'ancrage réussie est possible avec un nouveau cadre crédible.")

C("ecuador_1998", "Crise équatorienne et dollarisation", 1998, 2000, ["ECU"], "Amérique latine", ["bancaire", "souveraine", "change"], "systemic_crisis",
  lv={"banking": 1998, "sovereign": 1999}, tags_trigger=["El Niño", "chute du pétrole"], tags_transmission=["gel des dépôts"],
  sectors=["banques", "souverain"], sources=[LV],
  pre="Choc climatique El Niño et chute du pétrole.", debt="Dette publique élevée.", policy="Garantie générale des dépôts.",
  valuation="—", banks="Banques insolvables.", trigger="Faillites bancaires en série.", transmission="Gel des dépôts (1999), hyperdépréciation du sucre.",
  contagion="Faible.", response="Défaut sur les obligations Brady (1999), dollarisation (2000).", consequences="PIB −6 % en 1999.",
  distribution="Épargnants dont les dépôts ont été convertis à un taux défavorable.", lessons="Crise jumelle bancaire-souveraine.")

C("turkey_2000", "Crise turque 2000-2001", 2000, 2001, ["TUR"], "Europe / Moyen-Orient", ["bancaire", "change"], "systemic_crisis",
  lv={"banking": 2000, "currency": 2001}, fiscal=32, mstatus="lv2018_recalled",
  tags_trigger=["crise de liquidité interbancaire"], tags_transmission=["taux"], sectors=["banques publiques", "souverain"],
  sources=[LV],
  pre="Programme de désinflation avec ancrage glissant (1999).", debt="Banques gorgées de titres publics financés à court terme.",
  policy="Ancrage glissant.", valuation="—", banks="Banques publiques avec pertes cachées (« duty losses »).",
  trigger="Crise interbancaire de novembre 2000, conflit politique de février 2001.", transmission="Taux overnight à plusieurs milliers de %, flottement de la livre.",
  contagion="Faible.", response="Programme FMI, restructuration bancaire (BRSA), loi d'indépendance de la banque centrale.",
  consequences="PIB −5,7 % en 2001.", distribution="Coût budgétaire élevé.", lessons="Banques publiques comme passifs conditionnels de l'État.")

C("dotcom_2000", "Éclatement de la bulle Internet", 2000, 2002, ["USA"], "Mondial", ["actifs"], "non_systemic_crisis",
  dd=-78, dd_index="Nasdaq Composite (2000-02)", mstatus="market_recalled",
  tags_trigger=["valorisations", "hausse des taux"], tags_transmission=["effet richesse", "investissement"], sectors=["technologie", "télécoms"],
  sources=["Shiller (2000), Irrational Exuberance", "NBER"],
  pre="Diffusion d'Internet et forte hausse de la productivité.", debt="Levier limité sauf télécoms.",
  policy="Fed relève ses taux de 4,75 % à 6,5 % (1999-2000).", valuation="CAPE du S&P 500 au-delà de 40.",
  banks="Exposition limitée, sauf crédits aux télécoms.", trigger="Pic de mars 2000.",
  transmission="Chute de l'investissement technologique, récession légère de 2001.", contagion="Marchés mondiaux, Europe des télécoms.",
  response="Baisse des taux de 6,5 % à 1 %.", consequences="Pas de crise bancaire ; taux bas ensuite nourrissant la bulle immobilière.",
  distribution="Investisseurs individuels tardifs ; fondateurs et premiers investisseurs gagnants.",
  lessons="Bulle d'actions sans crédit : coût réel plus limité qu'une bulle de crédit — parallèle direct avec l'IA en 2026.")

C("argentina_2001", "Crise et défaut argentins", 2001, 2005, ["ARG"], "Amérique latine", ["souveraine", "bancaire", "change"], "systemic_crisis",
  lv={"banking": 2001, "currency": 2002, "sovereign": 2001}, loss=71, fiscal=9.6, mstatus="lv2018_recalled",
  tags_trigger=["perte d'accès au marché"], tags_transmission=["gel des dépôts", "dévaluation"], sectors=["souverain", "banques"],
  sources=[LV, RR],
  pre="Currency board depuis 1991, récession depuis 1998.", debt="Dette publique en dollars de l'ordre de 50 % du PIB.",
  policy="Pas de politique monétaire autonome.", valuation="Peso surévalué après la dévaluation brésilienne.",
  banks="Banques détenant beaucoup de dette publique.", trigger="Suspension du FMI en décembre 2001, corralito.",
  transmission="Gel des dépôts, émeutes, défaut sur environ 95 Md USD.", contagion="Uruguay 2002.",
  response="Fin de la convertibilité, pesification asymétrique, restructuration de 2005.",
  consequences="PIB −10,9 % en 2002, pauvreté au-delà de 50 %.", distribution="Classes moyennes épargnantes en dollars ; fonds vautours ensuite.",
  lessons="Le currency board ne protège pas d'un déséquilibre budgétaire.")

C("uruguay_2002", "Crise bancaire uruguayenne", 2002, 2005, ["URY"], "Amérique latine", ["bancaire", "change", "souveraine"], "systemic_crisis",
  lv={"banking": 2002, "currency": 2002, "sovereign": 2002}, tags_trigger=["contagion argentine"], tags_transmission=["fuite des dépôts"],
  sectors=["banques"], sources=[LV],
  pre="Place financière régionale, dépôts argentins.", debt="Dollarisation des dépôts et des prêts.", policy="Bande de change.",
  valuation="—", banks="Dépendance aux déposants non-résidents.", trigger="Corralito argentin.", transmission="Retrait de 45 % des dépôts.",
  contagion="—", response="Congé bancaire, échange de dette volontaire (2003).", consequences="PIB −7,7 % en 2002.",
  distribution="—", lessons="Un échange de dette volontaire et précoce limite les dégâts.")

C("gfc_us_2007", "Crise des subprimes et grande crise financière", 2007, 2009, ["USA"], "Mondial", ["bancaire", "immobilier", "systémique"], "systemic_crisis",
  lv={"banking": 2007}, loss=31, fiscal=4.5, dd=-56.8, dd_index="S&P 500 (oct. 2007-mars 2009)", mstatus="lv2018_recalled",
  tags_trigger=["chute de l'immobilier", "faillite de Lehman"], tags_transmission=["titrisation", "financement de gros", "ventes forcées"],
  sectors=["banques", "banques d'investissement", "immobilier", "assurance"], sources=[LV, "Financial Crisis Inquiry Commission (2011)"],
  pre="Taux bas après 2001, excédents d'épargne asiatiques.", debt="Dette des ménages à près de 100 % du PIB ; levier des banques d'investissement supérieur à 30.",
  policy="Taux directeurs à 1 % en 2003-04, puis hausses à 5,25 %.", valuation="Prix immobiliers en hausse de plus de 80 % (1997-2006).",
  banks="Système bancaire parallèle financé à court terme, produits structurés.", trigger="Défauts subprime (2007), faillite de Lehman Brothers (15 septembre 2008).",
  transmission="Gel du marché monétaire, ventes forcées, chute du crédit.", contagion="Banques européennes, commerce mondial (−12 % en 2009).",
  response="TARP, QE, garanties, lignes de swap, plans de relance du G20.", consequences="Grande récession, chômage US à 10 %.",
  distribution="Propriétaires saisis et salariés ; détenteurs d'actifs gagnants après le QE.",
  lessons="Surveiller l'intermédiation non bancaire, le financement de gros et la titrisation.")

C("uk_2007", "Crise bancaire britannique (Northern Rock, RBS, Lloyds)", 2007, 2011, ["GBR"], "Europe", ["bancaire"], "systemic_crisis",
  lv={"banking": 2007}, loss=25, fiscal=8.8, mstatus="lv2018_recalled",
  tags_trigger=["gel du marché monétaire"], tags_transmission=["financement de gros"], sectors=["banques"], sources=[LV, "Bank of England (2009)"],
  pre="Boom immobilier et du crédit.", debt="Bilans bancaires de plus de 4 fois le PIB.", policy="—", valuation="Immobilier cher.",
  banks="Northern Rock financé par titrisation.", trigger="Ruée sur Northern Rock (septembre 2007).", transmission="Pertes et faillites de RBS et HBOS.",
  contagion="Mondiale.", response="Nationalisation et recapitalisations, QE de la BoE.", consequences="Récession profonde.",
  distribution="Contribuables.", lessons="Taille du système bancaire relative à l'État.")

C("iceland_2008", "Effondrement bancaire islandais", 2008, 2011, ["ISL"], "Europe", ["bancaire", "change"], "systemic_crisis",
  lv={"banking": 2008, "currency": 2008}, loss=43, fiscal=44.2, dd=-95, dd_index="OMX Iceland 15", mstatus="lv2018_recalled",
  tags_trigger=["gel du financement"], tags_transmission=["change"], sectors=["banques"], sources=[LV],
  pre="Trois banques avec un bilan d'environ 10 fois le PIB.", debt="Prêts en devises aux ménages.", policy="Taux élevés, carry trade sur la couronne.",
  valuation="—", banks="Financement de marché et dépôts en ligne étrangers (Icesave).", trigger="Faillite de Lehman.",
  transmission="Faillite des trois banques en une semaine.", contagion="Déposants britanniques et néerlandais.",
  response="Contrôle des capitaux, scission banques domestiques / étrangères, créanciers non protégés.",
  consequences="Couronne en chute, reprise ensuite.", distribution="Créanciers étrangers ; ménages endettés en devises.",
  lessons="Une banque trop grande pour être sauvée.")

C("ireland_2008", "Crise bancaire irlandaise", 2008, 2013, ["IRL"], "Europe", ["bancaire", "immobilier", "souveraine"], "systemic_crisis",
  lv={"banking": 2008}, loss=106, fiscal=37.6, mstatus="lv2018_recalled",
  tags_trigger=["chute immobilière"], tags_transmission=["garantie bancaire générale"], sectors=["banques", "immobilier"], sources=[LV],
  pre="Boom immobilier dans la zone euro à taux bas.", debt="Crédit bancaire financé par le marché interbancaire européen.",
  policy="Taux BCE inadaptés au cycle irlandais.", valuation="Bulle immobilière.", banks="Anglo Irish Bank surexposée aux promoteurs.",
  trigger="Gel du financement en 2008.", transmission="Garantie générale du passif bancaire (septembre 2008) qui transfère le risque à l'État.",
  contagion="Crise de la zone euro.", response="NAMA (bad bank), programme UE-FMI (2010).", consequences="Dette publique de 25 % à plus de 110 % du PIB.",
  distribution="Contribuables ; créanciers seniors protégés.", lessons="Une garantie générale lie les sorts de l'État et des banques.")

C("spain_2008", "Crise bancaire espagnole", 2008, 2014, ["ESP"], "Europe", ["bancaire", "immobilier"], "systemic_crisis",
  lv={"banking": 2008}, tags_trigger=["chute immobilière"], tags_transmission=["caisses d'épargne"], sectors=["cajas", "immobilier"], sources=[LV],
  pre="Boom immobilier de 1997 à 2007.", debt="Crédit aux promoteurs.", policy="Taux BCE bas.", valuation="Bulle immobilière.",
  banks="Cajas sous influence politique.", trigger="Retournement immobilier.", transmission="Pertes, fusions de cajas.",
  contagion="Zone euro.", response="FROB, programme européen de 2012 pour les banques, SAREB.", consequences="Chômage au-delà de 25 %.",
  distribution="Jeunes et salariés précaires.", lessons="Gouvernance des banques publiques ou mutualistes.")

C("europe_banks_2008", "Crises bancaires d'Europe continentale (Fortis, Dexia, Hypo Real Estate)", 2008, 2012,
  ["DEU", "BEL", "NLD", "FRA", "AUT", "LUX"], "Europe", ["bancaire"], "systemic_crisis",
  lv={"banking": 2008}, tags_trigger=["exposition aux actifs américains"], tags_transmission=["financement en dollars"],
  sectors=["banques"], sources=[LV, "McGuire & von Peter (2009), The US dollar shortage in global banking, BIS QR"],
  pre="Banques européennes acheteuses de produits structurés américains.", debt="Besoin de financement en dollars de plusieurs milliers de Md.",
  policy="—", valuation="—", banks="Financement court en dollars d'actifs longs.", trigger="Faillite de Lehman.",
  transmission="Pénurie de dollars, nationalisations.", contagion="Transatlantique.", response="Lignes de swap Fed-BCE, recapitalisations nationales.",
  consequences="Sauvetages de Fortis, Dexia, HRE, IKB.", distribution="Contribuables nationaux.", lessons="Disparité de devises dans les bilans bancaires.")

C("eme_europe_2008", "Crise de l'Europe émergente (Lettonie, Hongrie, Ukraine)", 2008, 2010, ["LVA", "HUN", "UKR"], "Europe de l'Est",
  ["bancaire", "change"], "systemic_crisis", lv={"banking": 2008}, tags_trigger=["arrêt des flux de capitaux"], tags_transmission=["prêts en devises"],
  sectors=["banques"], sources=[LV, "Vienna Initiative (2009)"],
  pre="Convergence rapide financée par les banques mères occidentales.", debt="Prêts hypothécaires en francs suisses et en euros.",
  policy="Ancrages (Lettonie).", valuation="Bulles immobilières baltes.", banks="Filiales de banques autrichiennes, suédoises, italiennes.",
  trigger="Arrêt des financements après Lehman.", transmission="Dévaluations (Hongrie, Ukraine), dévaluation interne (Lettonie).",
  contagion="Banques mères occidentales.", response="Programmes FMI-UE, Initiative de Vienne (maintien de l'exposition des banques mères).",
  consequences="PIB letton −14 % en 2009.", distribution="Ménages endettés en devises.", lessons="Prêts en devises aux ménages.")

C("dubai_2009", "Moratoire de Dubai World", 2009, 2010, ["ARE"], "Moyen-Orient", ["entreprise publique", "immobilier"], "non_systemic_crisis",
  tags_trigger=["demande de moratoire"], tags_transmission=["spreads"], sectors=["immobilier", "conglomérats publics"],
  sources=["IMF Article IV UAE (2010)"],
  pre="Boom immobilier à Dubaï.", debt="Dette des entreprises liées à l'État.", policy="Ancrage au dollar.", valuation="Bulle immobilière.",
  banks="Banques régionales exposées.", trigger="Demande de moratoire sur 26 Md USD (novembre 2009).", transmission="Hausse des spreads régionaux.",
  contagion="Limitée.", response="Soutien d'Abou Dhabi, restructuration.", consequences="Restructuration ordonnée.",
  distribution="Créanciers.", lessons="Garanties implicites des entités publiques.")

C("eurozone_2010", "Crise des dettes souveraines de la zone euro", 2010, 2012, ["GRC", "IRL", "PRT", "ESP", "ITA", "CYP"], "Europe",
  ["souveraine", "bancaire"], "systemic_crisis", dd=-45, dd_index="Euro Stoxx Banks (2011)", mstatus="market_recalled",
  tags_trigger=["révision du déficit grec"], tags_transmission=["boucle États-banques", "spreads"], sectors=["souverains", "banques"],
  sources=[LV, "Lane (2012), The European Sovereign Debt Crisis, JEP"],
  pre="Convergence des taux à l'entrée dans l'euro, déficits courants au Sud.", debt="Dettes publiques élevées (Grèce, Italie) ou dettes privées transférées (Irlande, Espagne).",
  policy="Pas de prêteur en dernier ressort souverain jusqu'en 2012.", valuation="Spreads souverains quasi nuls avant 2008.",
  banks="Banques détenant la dette de leur propre État.", trigger="Révision du déficit grec (octobre 2009).",
  transmission="Hausse des spreads, programmes de sauvetage, austérité.", contagion="Irlande, Portugal, Espagne, Italie, Chypre.",
  response="FESF/MES, LTRO, puis « whatever it takes » (juillet 2012) et OMT.", consequences="Récession double, chômage record dans le Sud.",
  distribution="Salariés et contribuables du Sud ; créanciers protégés sauf en Grèce (PSI) et à Chypre.",
  lessons="Une union monétaire sans union bancaire ni filet budgétaire.")

C("greece_2012", "Défaut et restructuration grecs (PSI)", 2010, 2018, ["GRC"], "Europe", ["souveraine", "bancaire"], "systemic_crisis",
  lv={"banking": 2008, "sovereign": 2012}, loss=64, fiscal=27.3, mstatus="lv2018_recalled",
  tags_trigger=["perte d'accès au marché"], tags_transmission=["austérité", "fuite des dépôts"], sectors=["souverain", "banques"], sources=[LV],
  pre="Déficit public révisé à plus de 12 % du PIB.", debt="Dette publique supérieure à 120 % du PIB.", policy="Pas de dévaluation possible.",
  valuation="—", banks="Banques grecques détentrices d'obligations d'État.", trigger="Perte d'accès au marché (2010).",
  transmission="Programmes successifs, PSI de 2012 (décote de plus de 50 % pour les créanciers privés).", contagion="Zone euro.",
  response="Trois programmes (2010, 2012, 2015), contrôle des capitaux en 2015.", consequences="PIB −25 % entre 2008 et 2013.",
  distribution="Retraités, salariés ; créanciers privés décotés.", lessons="Retarder la restructuration augmente le coût.")

C("cyprus_2013", "Crise bancaire chypriote (bail-in)", 2011, 2015, ["CYP"], "Europe", ["bancaire"], "systemic_crisis",
  lv={"banking": 2011}, tags_trigger=["pertes sur la dette grecque"], tags_transmission=["bail-in des déposants"], sectors=["banques"], sources=[LV],
  pre="Bilans bancaires de 7 fois le PIB, dépôts non-résidents.", debt="—", policy="—", valuation="—",
  banks="Exposition aux obligations grecques décotées par le PSI.", trigger="Pertes du PSI de 2012.",
  transmission="Bail-in des dépôts non assurés (mars 2013).", contagion="Limitée.", response="Programme UE-FMI, contrôle des capitaux.",
  consequences="Liquidation de Laiki, recapitalisation de Bank of Cyprus.", distribution="Déposants non assurés (> 100 000 €).",
  lessons="Premier bail-in de déposants de la zone euro.")

C("us_downgrade_2011", "Dégradation de la note des États-Unis", 2011, 2011, ["USA"], "Mondial", ["marché", "souveraine"], "market_stress",
  dd=-19, dd_index="S&P 500 (avr.-oct. 2011)", mstatus="market_recalled",
  tags_trigger=["plafond de la dette"], tags_transmission=["aversion au risque"], sectors=["marchés"], sources=["S&P (5 août 2011)"],
  pre="Crise de la zone euro en cours.", debt="Dette publique américaine en forte hausse depuis 2008.", policy="Taux zéro, QE2 terminé.",
  valuation="—", banks="—", trigger="Bras de fer sur le plafond de la dette, dégradation AAA → AA+ par S&P.",
  transmission="Chute des actions, paradoxalement fuite vers les Treasuries.", contagion="Marchés mondiaux.",
  response="Relèvement du plafond, Operation Twist.", consequences="Pas de crise.", distribution="—",
  lessons="Le risque politique sur le plafond de la dette revient périodiquement.")

C("taper_2013", "Taper tantrum", 2013, 2013, ["IND", "IDN", "BRA", "TUR", "ZAF"], "Émergents", ["marché", "change"], "market_stress",
  tags_trigger=["annonce de la réduction des achats de la Fed"], tags_transmission=["sorties de capitaux"], sectors=["obligations émergentes"],
  sources=["Sahay et al. (2014), IMF SDN/14/09"],
  pre="QE et taux bas, afflux de capitaux vers les émergents.", debt="Dette en monnaie locale détenue par des étrangers.",
  policy="Fed évoque le ralentissement des achats (mai 2013).", valuation="Spreads émergents comprimés.", banks="—",
  trigger="Témoignage de Ben Bernanke (22 mai 2013).", transmission="Hausse des taux mondiaux, sorties de capitaux.",
  contagion="« Fragile Five ».", response="Hausses de taux dans les pays touchés, communication de la Fed.",
  consequences="Correction sans crise majeure.", distribution="—", lessons="Communication de la Fed et dépendance des émergents aux flux de portefeuille.")

C("russia_2014", "Crise du rouble", 2014, 2015, ["RUS"], "Europe de l'Est", ["change"], "non_systemic_crisis",
  lv={"currency": 2014}, tags_trigger=["chute du pétrole", "sanctions"], tags_transmission=["change"], sectors=["devises", "énergie"], sources=[LV],
  pre="Annexion de la Crimée et sanctions.", debt="Dette externe des entreprises en dollars.", policy="Rouble géré.", valuation="—",
  banks="Accès coupé aux marchés occidentaux.", trigger="Chute du pétrole de 50 %.", transmission="Rouble divisé par deux.",
  contagion="Pays de la CEI.", response="Taux directeur à 17 % (décembre 2014), flottement.", consequences="Récession 2015.",
  distribution="Ménages (inflation).", lessons="Les sanctions coupent l'accès au refinancement en devises.")

C("ukraine_2014", "Crise ukrainienne", 2014, 2016, ["UKR"], "Europe de l'Est", ["bancaire", "change", "souveraine"], "systemic_crisis",
  lv={"banking": 2014, "currency": 2014, "sovereign": 2015}, tags_trigger=["guerre"], tags_transmission=["change", "faillites bancaires"],
  sectors=["banques", "souverain"], sources=[LV],
  pre="Révolution de Maïdan et guerre dans le Donbass.", debt="Dette publique en devises.", policy="Ancrage abandonné.", valuation="—",
  banks="Prêts connectés aux oligarques.", trigger="Conflit armé.", transmission="Hryvnia divisée par trois, fermeture de près de 90 banques.",
  contagion="Limitée.", response="Programme FMI, restructuration de la dette (2015), nationalisation de PrivatBank (2016).",
  consequences="PIB −16 % sur 2014-15.", distribution="—", lessons="Choc géopolitique comme déclencheur de crise jumelle.")

C("oil_2014", "Effondrement des prix du pétrole", 2014, 2016, ["SAU", "NGA", "VEN", "AGO", "RUS"], "Mondial", ["matières premières"], "market_stress",
  tags_trigger=["offre de schiste", "stratégie OPEP"], tags_transmission=["recettes publiques", "crédit high yield énergie"],
  sectors=["énergie", "high yield"], sources=["Baffes et al. (2015), World Bank PRN/15/01"],
  pre="Pétrole au-dessus de 100 USD (2011-14).", debt="Dette high yield des producteurs de schiste.", policy="—", valuation="—",
  banks="Exposition aux prêts énergie.", trigger="Refus de l'OPEP de réduire sa production (novembre 2014).",
  transmission="Défauts dans le schiste américain, ajustements budgétaires des exportateurs.", contagion="Pays exportateurs (Venezuela, Angola, Nigeria).",
  response="Ajustements budgétaires, accord OPEP+ (2016).", consequences="Crise vénézuélienne aggravée.",
  distribution="Gains pour les importateurs, pertes pour les exportateurs.", lessons="Dépendance budgétaire aux matières premières.")

C("china_2015", "Krach boursier chinois et dévaluation du yuan", 2015, 2016, ["CHN"], "Asie de l'Est", ["marché", "change"], "market_stress",
  dd=-45, dd_index="Shanghai Composite (juin 2015-janv. 2016)", mstatus="market_recalled",
  tags_trigger=["bulle sur marge", "dévaluation surprise"], tags_transmission=["sorties de capitaux"], sectors=["actions", "devises"],
  sources=["IMF Article IV China (2016)"],
  pre="Bulle boursière alimentée par la marge.", debt="Endettement total chinois en forte hausse.", policy="Dévaluation de 1,9 % le 11 août 2015.",
  valuation="Shanghai Composite +150 % en un an.", banks="Produits de gestion de patrimoine.", trigger="Resserrement de la marge.",
  transmission="Krach, sorties de capitaux de l'ordre de 1 000 Md USD de réserves.", contagion="Krach mondial d'août 2015.",
  response="Achats de l'État, suspensions de cotation, contrôles des capitaux.", consequences="Stabilisation en 2016.",
  distribution="Investisseurs particuliers.", lessons="Les marchés interprètent les décisions de change chinoises comme des signaux.")

C("turkey_2018", "Crise de la livre turque", 2018, 2018, ["TUR"], "Europe / Moyen-Orient", ["change"], "non_systemic_crisis",
  lv={"currency": 2018}, tags_trigger=["sanctions américaines", "politique monétaire"], tags_transmission=["dette des entreprises en devises"],
  sectors=["devises", "entreprises"], sources=["IMF Article IV Turkey (2018)"],
  pre="Croissance par le crédit, déficit courant élevé.", debt="Dette des entreprises en devises.", policy="Pression politique contre la hausse des taux.",
  valuation="—", banks="Financement externe des banques.", trigger="Sanctions et tarifs américains (août 2018).",
  transmission="Livre −40 % sur l'année.", contagion="Argentine, Afrique du Sud.", response="Hausse du taux directeur à 24 %.",
  consequences="Récession, inflation durable.", distribution="Ménages.", lessons="L'indépendance de la banque centrale reste un indicateur de risque.")

C("argentina_2018", "Crise argentine 2018-2020", 2018, 2020, ["ARG"], "Amérique latine", ["change", "souveraine"], "systemic_crisis",
  lv={"currency": 2018}, tags_trigger=["perte de confiance"], tags_transmission=["change", "dette en dollars"], sectors=["souverain"],
  sources=["IMF (2021), Ex-Post Evaluation of Exceptional Access under the 2018 Stand-By Arrangement"],
  pre="Retour sur les marchés en 2016, emprunt à 100 ans (2017).", debt="Dette publique en devises.", policy="Ciblage d'inflation en échec.",
  valuation="—", banks="—", trigger="Sécheresse et hausse des taux US (2018).", transmission="Peso en chute.",
  contagion="Limitée.", response="Accord FMI de 57 Md USD (le plus grand de l'histoire du Fonds), contrôle des capitaux (2019).",
  consequences="Défaut et restructuration en 2020.", distribution="—", lessons="Récidive : neuvième défaut souverain argentin.")

C("lebanon_2019", "Effondrement financier libanais", 2019, 2026, ["LBN"], "Moyen-Orient", ["bancaire", "souveraine", "change"], "systemic_crisis",
  lv={"banking": 2019, "sovereign": 2020}, tags_trigger=["arrêt des entrées de dollars"], tags_transmission=["gel des dépôts", "hyperinflation"], sectors=["banques", "souverain"],
  sources=["World Bank (2021), Lebanon Economic Monitor, Spring 2021"],
  pre="Ancrage de la livre depuis 1997 financé par les dépôts de la diaspora.", debt="Dette publique de l'ordre de 170 % du PIB.",
  policy="« Ingénierie financière » de la banque centrale.", valuation="—", banks="Dépôts bancaires prêtés à la banque centrale et à l'État.",
  trigger="Arrêt des entrées de capitaux et manifestations (octobre 2019).", transmission="Gel informel des dépôts, défaut (mars 2020).",
  contagion="Faible.", response="Absence de plan de restructuration durable.",
  consequences="Classée par la Banque mondiale parmi les pires crises depuis le milieu du XIXe siècle.",
  distribution="Déposants ordinaires ; initiés ayant sorti leurs dollars.", lessons="Banques dont l'actif est l'État.")

C("repo_2019", "Tensions sur le marché du repo américain", 2019, 2019, ["USA"], "Amérique du Nord", ["liquidité"], "market_stress",
  tags_trigger=["rareté des réserves"], tags_transmission=["taux repo"], sectors=["marché monétaire"],
  sources=["Avalos, Ehlers & Eren (2019), BIS Quarterly Review, December"],
  pre="Réduction du bilan de la Fed.", debt="Émissions massives de Treasuries.", policy="Réserves bancaires en baisse.", valuation="—",
  banks="Contraintes de liquidité intrajournalière.", trigger="Échéance fiscale et règlement de Treasuries (17 septembre 2019).",
  transmission="Taux repo à 10 %.", contagion="Aucune.", response="Opérations de repo de la Fed, reprise des achats de T-bills.",
  consequences="Création du Standing Repo Facility (2021).", distribution="—", lessons="La liquidité du marché du Trésor dépend du bilan de la Fed.")

C("covid_2020", "Choc Covid-19 et ruée vers la liquidité", 2020, 2021, ["WLD"], "Mondial", ["choc exogène", "liquidité"], "systemic_crisis",
  dd=-33.9, dd_index="S&P 500 (févr.-mars 2020)", mstatus="market_recalled",
  tags_trigger=["pandémie"], tags_transmission=["arrêt de l'activité", "ventes forcées de Treasuries", "fonds monétaires"],
  sectors=["toute l'économie", "fonds", "marché du Trésor"], sources=["FSB (2020), Holistic Review of the March Market Turmoil"],
  pre="Expansion longue, dette des entreprises élevée.", debt="Dette mondiale record.", policy="Taux bas.",
  valuation="Actions chères.", banks="Banques bien capitalisées après Bâle III.", trigger="Pandémie et confinements.",
  transmission="Ruée vers le cash (mars 2020), dysfonctionnement du marché du Trésor, fonds monétaires.",
  contagion="Mondiale et simultanée.", response="Taux zéro, QE illimité, facilités de crédit, plans budgétaires massifs.",
  consequences="PIB mondial −2,8 % en 2020, puis reprise rapide et inflation.", distribution="Gains pour les détenteurs d'actifs ; pertes pour les travailleurs des services.",
  lessons="Les intermédiaires non bancaires amplifient la demande de liquidité.")

C("em_defaults_2020", "Vague de défauts souverains (Zambie, Sri Lanka, Ghana)", 2020, 2024, ["ZMB", "LKA", "GHA"], "Émergents",
  ["souveraine"], "systemic_crisis", tags_trigger=["Covid", "hausse des taux", "prix alimentaires"], tags_transmission=["accès au marché"],
  sectors=["souverains"], sources=["IMF/World Bank (2023), Common Framework updates"],
  pre="Euro-obligations émises dans les années de taux bas.", debt="Dette publique élevée, créanciers chinois et privés.",
  policy="Hausses de taux mondiales (2022).", valuation="—", banks="Banques domestiques détentrices de dette publique.",
  trigger="Covid puis choc des prix (2022).", transmission="Défauts : Zambie (2020), Sri Lanka (2022), Ghana (2022).",
  contagion="Faible mais vague.", response="Cadre commun du G20, restructurations lentes.", consequences="Pénuries (Sri Lanka), crise politique.",
  distribution="Populations ; créanciers décotés.", lessons="Coordination des créanciers publics et privés.")

C("china_property_2021", "Crise immobilière chinoise (Evergrande, Country Garden)", 2021, 2025, ["CHN"], "Asie de l'Est",
  ["immobilier", "entreprises"], "non_systemic_crisis", tags_trigger=["règle des trois lignes rouges"],
  tags_transmission=["préventes", "finances locales"], sectors=["promoteurs", "collectivités locales", "fiducies"],
  sources=["IMF Article IV China (2023, 2024)"],
  pre="Immobilier à environ un quart de l'activité.", debt="Promoteurs financés par préventes et obligations en dollars.",
  policy="« Trois lignes rouges » (2020) limitant l'endettement des promoteurs.", valuation="Prix rapportés aux revenus parmi les plus élevés du monde.",
  banks="Fiducies et banques régionales exposées.", trigger="Défaut d'Evergrande (2021).",
  transmission="Chute des ventes, défauts en chaîne, pression sur les finances locales (LGFV).", contagion="Limitée hors Chine (obligations HY asiatiques).",
  response="Assouplissements ciblés, programme de logements « liste blanche ».", consequences="Croissance plus lente, pressions déflationnistes.",
  distribution="Ménages acheteurs sur plan, détenteurs d'obligations.", lessons="Endettement caché des collectivités locales.")

C("bond_rout_2022", "Krach obligataire et choc d'inflation", 2022, 2022, ["WLD"], "Mondial", ["taux", "inflation"], "market_stress",
  dd=-25.4, dd_index="S&P 500 (janv.-oct. 2022)", mstatus="market_recalled",
  tags_trigger=["inflation", "hausse des taux la plus rapide depuis 1980"], tags_transmission=["duration"], sectors=["obligations", "actions"],
  sources=["BIS Annual Economic Report 2023"],
  pre="Relance post-Covid, chaînes d'approvisionnement saturées, guerre en Ukraine.", debt="Dette record à taux bas.",
  policy="Fed de 0,25 % à 4,5 % en un an.", valuation="Taux réels négatifs, actions chères.", banks="Pertes latentes sur titres.",
  trigger="Inflation à 9 % aux États-Unis.", transmission="Baisse simultanée des actions et des obligations.",
  contagion="Mondiale.", response="Resserrement monétaire mondial.", consequences="Pertes latentes à l'origine de 2023.",
  distribution="Épargnants obligataires, fonds de pension à levier.", lessons="Corrélation actions-obligations positive en régime d'inflation.")

C("uk_ldi_2022", "Crise des fonds LDI britanniques", 2022, 2022, ["GBR"], "Europe", ["liquidité", "souveraine"], "non_systemic_crisis",
  tags_trigger=["mini-budget"], tags_transmission=["appels de marge", "ventes forcées de gilts"], sectors=["fonds de pension", "gilts"],
  sources=["Bank of England (2022), Financial Stability Report, December"],
  pre="Stratégies LDI à levier des fonds de pension.", debt="Levier via dérivés et repo.", policy="Hausse des taux de la BoE.",
  valuation="—", banks="—", trigger="Mini-budget de septembre 2022.", transmission="Taux longs +100 pb en quelques jours, appels de marge, ventes forcées.",
  contagion="Faible.", response="Achats d'urgence de gilts par la BoE.", consequences="Démission de la Première ministre.",
  distribution="—", lessons="Une crise de liquidité peut naître sur le marché souverain d'un pays avancé.")

C("crypto_2022", "Effondrement crypto (Terra/Luna, FTX)", 2022, 2022, ["WLD"], "Mondial", ["crypto"], "market_stress",
  dd=-77, dd_index="Bitcoin (nov. 2021-nov. 2022)", mstatus="market_recalled",
  tags_trigger=["décrochage d'un stablecoin algorithmique", "fraude"], tags_transmission=["contagion entre plateformes"],
  sectors=["crypto"], sources=["FSB (2022), Assessment of Risks to Financial Stability from Crypto-assets"],
  pre="Boom crypto à taux zéro.", debt="Levier élevé des plateformes.", policy="Hausse des taux.", valuation="Bulle.",
  banks="Banques crypto (Silvergate).", trigger="Décrochage de TerraUSD (mai 2022), faillite de FTX (novembre 2022).",
  transmission="Faillites de Celsius, Three Arrows, FTX.", contagion="Faible vers la finance traditionnelle.", response="Faillites, poursuites.",
  consequences="Durcissement réglementaire (MiCA).", distribution="Investisseurs particuliers.", lessons="Stablecoins = risque de ruée.")

C("svb_2023", "Faillites de banques régionales américaines (SVB, Signature, First Republic)", 2023, 2023, ["USA"], "Amérique du Nord",
  ["bancaire"], "systemic_crisis", tags_trigger=["pertes latentes", "ruée numérique"], tags_transmission=["retraits de dépôts"],
  sectors=["banques régionales"], sources=["Federal Reserve (2023), Review of the Supervision and Regulation of Silicon Valley Bank"],
  pre="Dépôts gonflés pendant la pandémie, investis en titres longs.", debt="—", policy="Hausse des taux de 500 pb.", valuation="—",
  banks="Dépôts non assurés majoritaires, pertes latentes non couvertes.", trigger="Annonce de pertes et ruée du 9-10 mars 2023 (42 Md USD en un jour).",
  transmission="Ruées sur les banques régionales.", contagion="Credit Suisse.", response="Garantie de tous les dépôts (exception systémique), BTFP.",
  consequences="Trois des quatre plus grosses faillites bancaires américaines.", distribution="Actionnaires et créanciers obligataires.",
  lessons="Vitesse des ruées numériques ; risque de taux dans le portefeuille bancaire.")

C("credit_suisse_2023", "Chute de Credit Suisse", 2023, 2023, ["CHE"], "Europe", ["bancaire"], "systemic_crisis",
  tags_trigger=["perte de confiance"], tags_transmission=["retraits de clients"], sectors=["banques systémiques mondiales"],
  sources=["Swiss Federal Council (2024), Report on Banking Stability"],
  pre="Scandales répétés (Archegos, Greensill).", debt="—", policy="—", valuation="—", banks="Pertes et fuite des clients.",
  trigger="Contagion de SVB (mars 2023).", transmission="Retraits massifs.", contagion="Marchés AT1.",
  response="Rachat par UBS avec garanties publiques, annulation de 16 Md CHF d'obligations AT1.",
  consequences="Première faillite d'une banque systémique mondiale après 2008.", distribution="Porteurs d'AT1 avant actionnaires.",
  lessons="Résolution d'une banque systémique mondiale encore improvisée.")

C("yen_carry_2024", "Débouclement du carry trade sur le yen", 2024, 2024, ["JPN", "USA"], "Mondial", ["marché"], "market_stress",
  dd=-12.4, dd_index="Nikkei 225 (5 août 2024, une séance)", mstatus="market_recalled",
  tags_trigger=["hausse des taux de la BoJ"], tags_transmission=["levier", "volatilité"], sectors=["actions", "devises"],
  sources=["BIS Quarterly Review, September 2024"],
  pre="Emprunts en yen à taux nul pour acheter des actifs.", debt="Levier des stratégies de portage.", policy="Hausse de la BoJ (juillet 2024).",
  valuation="—", banks="—", trigger="Hausse surprise et chiffres d'emploi US faibles.", transmission="Débouclement, pic du VIX.",
  contagion="Mondiale, brève.", response="Communication de la BoJ.", consequences="Rebond rapide.", distribution="—", lessons="Positions de portage invisibles mais massives.")

C("tariff_2025", "Choc tarifaire américain", 2025, 2025, ["USA", "CHN", "WLD"], "Mondial", ["marché", "géopolitique"], "market_stress",
  dd=-19, dd_index="S&P 500 (févr.-avr. 2025)", mstatus="market_recalled",
  tags_trigger=["hausse généralisée des droits de douane"], tags_transmission=["chaînes d'approvisionnement", "marché du Trésor"],
  sectors=["commerce", "actions"], sources=["IMF World Economic Outlook, April 2025"],
  pre="Valorisations élevées, concentration sur la technologie.", debt="Dette publique américaine élevée.", policy="Fed en pause.",
  valuation="Indices très concentrés.", banks="—", trigger="Annonce tarifaire du 2 avril 2025.",
  transmission="Chute des actions, hausse des taux longs, baisse du dollar.", contagion="Mondiale.", response="Pauses tarifaires.",
  consequences="Choc de commerce durable.", distribution="Importateurs et ménages américains.", lessons="Le statut de valeur refuge du Trésor peut être questionné.")

C("iran_oil_2026", "Guerre d'Iran, choc pétrolier et stress du crédit privé", 2026, None, ["WLD", "USA"], "Mondial",
  ["géopolitique", "énergie", "crédit privé"], "market_stress",
  tags_trigger=["guerre au Moyen-Orient", "défauts du crédit privé"], tags_transmission=["inflation", "taux", "rachats bloqués"],
  sectors=["énergie", "crédit privé", "souverains"],
  sources=["IMF Global Financial Stability Report, April and October 2026", "Fitch Ratings (2026), US private credit default rate 5.8% in January 2026",
           "FOMC statement, 9 December 2026"],
  pre="Dette mondiale record et valorisations concentrées sur l'IA.", debt="Dette mondiale de 372 000 Md USD (IIF, T3 2026).",
  policy="La Fed relève ses taux à 4,00-4,25 % (décembre 2026).", valuation="Concentration record des indices sur l'IA.",
  banks="Risques migrés vers les intermédiaires non bancaires (FMI).", trigger="Guerre au Moyen-Orient (fin février 2026) et pétrole au-dessus de 100 USD.",
  transmission="Inflation, hausse des taux, fonds de crédit privé qui limitent les rachats.", contagion="En cours d'évaluation.",
  response="Resserrement monétaire.", consequences="Épisode en cours : classé stress de marché tant qu'aucune crise bancaire ou souveraine n'est avérée.",
  distribution="Importateurs d'énergie ; producteurs d'énergie gagnants.", lessons="Le FMI cite trois risques : correction IA, taux souverains, cyber.")


def severity(c: dict) -> tuple[float | None, float]:
    """Score de sévérité 0-10 calculé à partir de grandeurs observables (pas d'attribution libre).
    Composantes normalisées 0-1 et poids : portée géographique 0,25 ; classification 0,20
    (systémique 1, non systémique 0,5, stress de marché 0,2) ; perte de production 0,20 (plafond 100 % du PIB) ;
    coût budgétaire 0,10 (plafond 50 %) ; baisse des actions 0,10 (plafond 80 %) ; durée 0,15 (plafond 10 ans).
    Une composante manquante compte pour zéro : le score est une BORNE BASSE, publiée avec la part des poids
    effectivement documentée (`severity_coverage`). On ne renormalise pas, pour ne pas favoriser les épisodes
    peu documentés."""
    m = c["metrics"]
    scope = 1.0 if c["region"] == "Mondial" else (0.6 if len(c["countries"]) > 2 else 0.3)
    cls = {"systemic_crisis": 1.0, "non_systemic_crisis": 0.5, "market_stress": 0.2}[c["classification"]]
    comps = [(0.25, scope), (0.20, cls)]
    covered = 0.45
    if m["output_loss_pct_gdp"] is not None:
        comps.append((0.20, min(m["output_loss_pct_gdp"] / 100, 1))); covered += 0.20
    if m["fiscal_cost_pct_gdp"] is not None:
        comps.append((0.10, min(m["fiscal_cost_pct_gdp"] / 50, 1))); covered += 0.10
    if m["equity_drawdown_pct"] is not None:
        comps.append((0.10, min(abs(m["equity_drawdown_pct"]) / 80, 1))); covered += 0.10
    if c["end_year"]:
        comps.append((0.15, min((c["end_year"] - c["start_year"] + 1) / 10, 1))); covered += 0.15
    return round(10 * sum(a * b for a, b in comps), 1), round(covered, 2)


def verify_against_lv(here: pathlib.Path) -> list[dict]:
    """Remplace les chiffres saisis de mémoire par ceux du FMI (WP/2026/094, table A1) quand l'épisode y figure,
    et renvoie la liste des écarts corrigés."""
    import csv
    path = here / "lv_1970_2025.csv"
    if not path.exists():
        return []
    lv = {(r["country"], int(r["start_year"])): r for r in csv.DictReader(path.open(encoding="utf-8"))}
    f = lambda v: None if v in ("", None) else float(v)
    report = []
    for c in CRISES:
        y = (c["laeven_valencia"] or {}).get("banking")
        if not y:
            continue
        row = next((lv[(k, y)] for k in c["countries"] if (k, y) in lv), None)
        if row is None:
            continue
        m = c["metrics"]
        for key, col in (("output_loss_pct_gdp", "output_loss_pct_gdp"), ("fiscal_cost_pct_gdp", "fiscal_cost_pct_gdp")):
            new = f(row[col])
            if m[key] != new:
                report.append({"crise": c["id"], "champ": key, "saisi": m[key], "fmi_2026": new})
            m[key] = new
        m["status"] = "lv2026_verified"
        m["lv_country"] = row["country"]
        c["sources"].append("Laeven & Valencia (2026), Systemic Banking Crises Database: 1970-2025, IMF WP/2026/094, table A1")
    return report


def main() -> None:
    here = pathlib.Path(__file__).resolve().parent
    report = verify_against_lv(here)
    (here / "verification_lv.yaml").write_text(yaml.safe_dump(report, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"{len(report)} valeurs corrigées d'après le FMI (2026)")
    ids = [c["id"] for c in CRISES]
    assert len(ids) == len(set(ids))
    for c in CRISES:
        c["severity"], c["severity_coverage"] = severity(c)
        assert c["classification"] in {"systemic_crisis", "non_systemic_crisis", "market_stress"}
        assert 1980 <= c["start_year"] <= 2026 and (c["end_year"] is None or c["end_year"] >= c["start_year"])
    CRISES.sort(key=lambda c: (c["start_year"], c["id"]))
    (here / "crises.yaml").write_text(yaml.safe_dump(CRISES, allow_unicode=True, sort_keys=False), encoding="utf-8")
    from collections import Counter
    print(len(CRISES), Counter(c["classification"] for c in CRISES))


if __name__ == "__main__":
    main()
