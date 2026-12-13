"use client";
import { Card, Grid, Missing, PageTitle } from "@/components/ui";

const DIMS: [string, string][] = [["Souverain", "dette publique, intérêts/recettes, solde primaire, part en devises"], ["Bancaire", "capital, créances douteuses, crédit/dépôts, z-score"],
  ["Crédit privé", "écart de crédit, service de la dette, croissance du crédit, dette des ménages"], ["Change", "écart du TCER, solde courant, dette CT/réserves, réserves"],
  ["Valorisations", "écart des prix immobiliers, prix/revenu, capitalisation/PIB"], ["Liquidité", "taux réel, VIX, spread high yield"],
  ["Concentration de richesse", "top 1 %, 50 % du bas, part du travail"], ["Disruption technologique", "exposition à l'IA, productivité"],
  ["Géopolitique", "GPR, dépenses militaires, ouverture"], ["Énergie", "dépendance, intensité, rentes"]];

export default function Radar() {
  return (
    <>
      <PageTitle n="08" title="Radar systémique" lead="Dix sous-scores par pays en percentiles de leur propre historique (sans information future), composite à poids configurables et indicateur d'accélération. Un score composite n'est jamais une probabilité de crise." />
      <Grid>
        <Card title="Scores par pays" meta={{ unit: "percentile 0-100", period: "dernière observation", source: "models/radar.py", status: "missing" }}>
          <Missing what="scores du radar" why="Le radar exige au moins 8 ans d'historique par indicateur et par pays ; aucune des sources concernées (FMI, BIS, Banque mondiale, WID) n'est encore ingérée." next="autoriser les domaines puis `make ingest && make radar`." />
        </Card>
        <Card title="Méthode (documentée)">
          <table className="w-full text-xs"><tbody>{DIMS.map(([d, i]) => <tr key={d} className="border-t border-zinc-800"><td className="py-1 pr-3 font-medium">{d}</td><td className="text-zinc-400">{i}</td></tr>)}</tbody></table>
          <p className="text-[11px] text-zinc-500 mt-2">Chaque sous-score = moyenne des percentiles orientés (haut = vulnérable). Couverture affichée par dimension (ex. 3/4). La conversion en probabilité passe uniquement par le modèle d'alerte précoce s'il est validé.</p>
        </Card>
      </Grid>
    </>
  );
}
