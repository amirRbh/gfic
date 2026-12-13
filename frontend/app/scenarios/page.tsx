"use client";
import { useState } from "react";
import { Bars, Fan, Lines } from "@/components/charts";
import { Card, Grid, Loading, PageTitle, Select } from "@/components/ui";
import { fmt, SCEN_COLORS, SCEN_LABEL } from "@/lib/api";
import { fanOf, medians, metaFrom, useOutput } from "@/lib/outputs";

export default function Scenarios() {
  const t = useOutput("scenario_trajectories");
  const occ = useOutput("regime_occupancy");
  const sens = useOutput("sensitivity_public_debt");
  const [v, setV] = useState("public_debt");
  const [scen, setScen] = useState("B");
  const vars = t.data?.meta?.variables ?? {};
  const rows = t.data?.rows ?? [];
  const mt = { period: "2027-2056", source: "Moteur de scénarios GFIC (M7)", status: "model_output" as const, ...metaFrom(t.data ?? undefined) };
  const unit = vars[v]?.unit ?? "";
  const isProb = v === "systemic_crisis" || v === "crisis_cum";
  return (
    <>
      <PageTitle n="11" title="Moteur de scénarios 2056" lead="Trois régimes reliés par une chaîne de Markov (transitions possibles chaque année), crises systémiques endogènes, résolution des dettes extrêmes et six queues de risque. Chaque trajectoire est conditionnelle aux hypothèses du registre, pas une prévision ponctuelle." />
      <div className="flex flex-wrap gap-3 mb-4">
        <Select label="Variable" value={v} onChange={setV} options={Object.entries(vars).map(([k, x]) => [k, (x as { label: string }).label])} />
        <Select label="Scénario" value={scen} onChange={setScen} options={["A", "B", "C", "ensemble"].map((s) => [s, SCEN_LABEL[s]])} />
      </div>
      {!rows.length ? <Loading error={t.error} /> : (
        <>
          <Grid>
            <Card title={`${vars[v]?.label} — comparaison des médianes`} meta={{ ...mt, unit }}>
              <Lines data={medians(rows, v, ["A", "B", "C", "ensemble"], isProb ? "mean" : "p50")} x="annee"
                series={["A", "B", "C", "ensemble"].map((s) => ({ key: s, label: SCEN_LABEL[s], color: SCEN_COLORS[s], dashed: s === "ensemble" }))} yFmt={(x) => fmt(x, isProb ? 2 : 0)} />
            </Card>
            <Card title={`${vars[v]?.label} — ${SCEN_LABEL[scen]}, intervalle P10-P90`} meta={{ ...mt, unit }}>
              {isProb ? <p className="text-xs text-zinc-500">Variable de probabilité : voir la comparaison des moyennes.</p> : <Fan data={fanOf(rows, scen, v)} scen={scen} />}
            </Card>
          </Grid>
          <div className="h-4" />
          <Card title="Points de comparaison (médianes)" meta={{ ...mt, unit: "voir lignes" }}>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr className="text-zinc-500 text-left"><th className="py-1">Variable</th><th>Scénario</th>{[2030, 2035, 2040, 2045, 2050, 2056].map((y) => <th key={y} className="text-right">{y}</th>)}</tr></thead>
                <tbody>{["growth", "gdp_pc_index", "inflation", "real_rate", "public_debt", "private_debt", "wealth_top1", "wealth_bottom50", "tfp", "ai_adoption", "tech_unemployment", "energy_price", "share_CHN", "share_USA", "share_IND", "crisis_cum"].flatMap((k) =>
                  ["A", "B", "C"].map((s) => (
                    <tr key={k + s} className="border-t border-zinc-800"><td className="py-1">{s === "A" ? vars[k]?.label : ""}</td><td style={{ color: SCEN_COLORS[s] }}>{s}</td>
                      {[2030, 2035, 2040, 2045, 2050, 2056].map((y) => { const r = rows.find((x) => x.scenario === s && x.annee === y); const val = r?.[`${k}_${k === "crisis_cum" ? "mean" : "p50"}`];
                        return <td key={y} className="text-right tabular-nums">{fmt(val, k === "ai_adoption" || k === "crisis_cum" ? 2 : 1)}</td>; })}</tr>)))}</tbody>
              </table>
            </div>
          </Card>
          <div className="h-4" />
          <Grid>
            <Card title="Transitions : part des trajectoires dans chaque régime" meta={{ unit: "fraction des simulations", period: "2027-2056", source: "chaîne de Markov du registre", status: "model_output",
              assumptions: `poids initiaux 20/50/30, distribution stationnaire ${JSON.stringify(t.data?.meta?.stationary_distribution ?? {})}` }}>
              {!occ.data?.rows ? <Loading error={occ.error} /> : <Lines data={occ.data.rows} x="annee" yFmt={(x) => x.toFixed(2)} series={["A", "B", "C"].map((s) => ({ key: s, label: SCEN_LABEL[s], color: SCEN_COLORS[s] }))} />}
            </Card>
            <Card title="Sensibilité : dette publique 2056 (scénario central)" meta={{ unit: "% du PIB (médiane)", period: "2056", source: "tornado GFIC", status: "model_output", assumptions: "chaque hypothèse varie de ± delta, les autres fixes" }}>
              {!sens.data?.rows ? <Loading error={sens.error} /> : (
                <Bars data={sens.data.rows.map((r) => ({ p: `${r.parameter} ±${r.delta}`, bas: r.low - r.base, haut: r.high - r.base }))} x="p" layout="vertical" height={260}
                  series={[{ key: "bas", label: "−Δ (écart à la base)", color: "#3b6fd4" }, { key: "haut", label: "+Δ (écart à la base)", color: "#d4513b" }]} />
              )}
            </Card>
          </Grid>
        </>
      )}
    </>
  );
}
