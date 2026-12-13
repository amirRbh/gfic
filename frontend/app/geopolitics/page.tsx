"use client";
import { useState } from "react";
import { Bars, Lines } from "@/components/charts";
import { Card, Grid, Loading, PageTitle, Select } from "@/components/ui";
import { SCEN_LABEL, useApi } from "@/lib/api";
import { metaFrom, useOutput, type Row } from "@/lib/outputs";

const REG: [string, string, string][] = [["share_CHN", "Chine", "#d4513b"], ["share_USA", "États-Unis", "#3b6fd4"], ["share_EU", "UE", "#c9b03a"], ["share_IND", "Inde", "#2f9e6e"]];
const EV: Record<string, string> = { pandemic: "Pandémie", great_power_war: "Conflit entre grandes puissances", sovereign_major: "Crise d'un grand souverain",
  quantum_break: "Rupture quantique", cyber_fmi: "Cyberattaque systémique", climate_shock: "Choc climatique", systemic_crisis: "Crise systémique", debt_resolution: "Résolution de dette" };

export default function Geo() {
  const t = useOutput("scenario_trajectories");
  const ev = useOutput("tail_events");
  const cat = useApi<Row[]>("/catalogue?family=8");
  const [scen, setScen] = useState("B");
  const rows = (t.data?.rows ?? []).filter((r) => r.scenario === scen).map((r) => Object.fromEntries([["annee", r.annee], ...REG.map(([k]) => [k, r[`${k}_p50`]])]));
  const evRows = ["A", "B", "C"].length && ev.data?.rows ? Object.values(ev.data.rows.reduce((acc: Record<string, Row>, r) => {
    if (r.scenario === "ensemble") return acc;
    (acc[r.evenement] ??= { evenement: EV[r.evenement] ?? r.evenement })[r.scenario] = Math.round(r.proba_30a * 1000) / 10;
    return acc;
  }, {})) : [];
  return (
    <>
      <PageTitle n="06" title="Intelligence géopolitique" lead="Déplacement du centre de gravité économique, fragmentation et queues de risque géopolitiques. Les parts régionales partent des estimations 2025 (provisoires, sources divergentes conservées) et évoluent par différentiel de croissance." />
      <div className="mb-4"><Select label="Scénario" value={scen} onChange={setScen} options={["A", "B", "C", "ensemble"].map((s) => [s, SCEN_LABEL[s]])} /></div>
      <Grid>
        <Card title="Parts du PIB mondial en PPA (médiane)" meta={{ unit: "% du PIB mondial (PPA)", period: "2027-2056", source: "GFIC ; départ EAC-PM/FMI, World Economics, Eurostat", status: "model_output", ...metaFrom(t.data ?? undefined, " ; différentiels régionaux par scénario") }}>
          {!rows.length ? <Loading error={t.error} /> : <Lines data={rows} x="annee" series={REG.map(([k, l, c]) => ({ key: k, label: l, color: c }))} />}
        </Card>
        <Card title="Probabilité d'au moins un événement d'ici 2056" meta={{ unit: "% des trajectoires", period: "2027-2056", source: "Moteur GFIC ; pandémie : Marani et al. (2021)", status: "model_output", assumptions: "probabilités annuelles du registre tail_risks" }}>
          {!evRows.length ? <Loading error={ev.error} /> : <Bars data={evRows} x="evenement" layout="vertical" height={320} series={[{ key: "A", label: "A", color: "#2f9e6e" }, { key: "B", label: "B", color: "#3b6fd4" }, { key: "C", label: "C", color: "#d4513b" }]} />}
        </Card>
        <Card title="Indicateurs suivis : géopolitique et commerce" meta={{ unit: "—", period: "—", source: "catalogue GFIC", status: "missing" }}>
          {!cat.data ? <Loading error={cat.error} /> : (
            <table className="w-full text-xs"><thead><tr className="text-zinc-500 text-left"><th>Indicateur</th><th>Source</th><th>Accès</th></tr></thead>
              <tbody>{cat.data.map((c) => <tr key={c.id} className="border-t border-zinc-800"><td className="py-1">{c.name}</td><td>{c.primary_source}</td><td className="font-mono text-[10px]">{c.retrieval.connector}</td></tr>)}</tbody></table>
          )}
          <p className="text-[11px] text-zinc-500 mt-2">Carte des flux de capitaux : prévue sur les statistiques bancaires territoriales BIS (v0.6), affichée dès l'ingestion.</p>
        </Card>
      </Grid>
    </>
  );
}
