# Annuaire des sources

| Identifiant | Institution | Accès | Format | Licence / redistribution | Connecteur |
|---|---|---|---|---|---|
| `imf_datamapper` | FMI — WEO, Fiscal Monitor, Global Debt Database | `https://www.imf.org/external/datamapper/api/v1/{indicateur}` | JSON | Conditions FMI : réutilisation libre avec citation | `ingestion/imf.py` |
| `imf_sdmx` | FMI — IFS, FSI, COFER, PCPS | `https://api.imf.org/external/sdmx/3.0/` (SDMX 3.0) | SDMX-JSON | Idem | `ingestion/imf.py` |
| `bis` | Banque des règlements internationaux | `https://stats.bis.org/api/v2/data/dataflow/BIS/{flux}/1.0/{clé}` | SDMX-CSV | Libre avec citation | `ingestion/bis.py` |
| `worldbank` | Banque mondiale — WDI, IDS, GFDD | `https://api.worldbank.org/v2/country/{iso}/indicator/{code}?format=json` | JSON | CC BY 4.0 | `ingestion/worldbank.py` |
| `fred` | Fed de St. Louis (FRED/ALFRED) | `https://api.stlouisfed.org/fred/series/observations` (clé gratuite) | JSON | Selon la série (ICE : historique restreint) | `ingestion/fred.py` |
| `oecd` | OCDE | `https://sdmx.oecd.org/public/rest/data/{agence},{flux},{version}/{clé}` | SDMX-CSV | Libre avec citation | `ingestion/oecd.py` |
| `ecb` | BCE (Data Portal) | `https://data-api.ecb.europa.eu/service/data/{flux}/{clé}` | SDMX-CSV | Libre avec citation | `ingestion/ecb.py` |
| `wid` | World Inequality Database | `https://wid.world` (bulk ZIP) ou paquet R/Stata | CSV | CC BY 4.0 | `ingestion/wid.py` |
| `ilo` | OIT — ILOSTAT | `https://rplumber.ilo.org/data/indicator/` | CSV | Libre avec citation | `ingestion/ilo.py` |
| `un_wpp` | ONU — World Population Prospects | `https://population.un.org/dataportalapi/api/v1/` | JSON | Libre | catalogué |
| `github_owid` | Our World in Data (GitHub) | `https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv` | CSV | CC BY 4.0 | `ingestion/owid.py` |
| `file` | Fichiers de recherche (Laeven & Valencia, JST, Shiller, PWT, FSB, GPR…) | Téléchargement manuel ou automatisé, dépôt dans `data/raw/manual/` | XLSX/CSV | Variable, enregistrée dans `sources.yaml` | `ingestion/manual.py` |
| `paid` | Bloomberg, LSEG, S&P, J.P. Morgan, Preqin, IFR | Licence requise | — | Non redistribuable | non connecté |

Pour chaque série ingérée, le registre de provenance (`provenance` dans la base) enregistre : identifiant de source, URL exacte appelée, date de récupération, période d'observation, date de publication déclarée, empreinte SHA-256 de la réponse brute, version du connecteur, licence.

## Données de référence pour les crises
- Laeven, L. & Valencia, F. (2018), *Systemic Banking Crises Revisited*, IMF WP/18/206 : 151 crises bancaires, 236 crises de change et 74 crises souveraines entre 1970 et 2017.
- Jordà, Schularick & Taylor, *Macrohistory Database* (R6) : 18 économies avancées, 1870-2020.
- Reinhart & Rogoff, *This Time Is Different* (2009) et base associée.
- Banque du Canada & Banque d'Angleterre, *Sovereign Default Database*.
