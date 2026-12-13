"use client";
import { useState } from "react";
import { Bars, Fan, Lines } from "@/components/charts";
import { Card, Grid, Loading, PageTitle, Select } from "@/components/ui";
import { SCEN_COLORS, SCEN_LABEL } from "@/lib/api";
import { fanOf, medians, metaFrom, useOutput } from "@/lib/outputs";

export default function Wealth() {
  const t = useOutput("scenario_trajectories");
  const sens = useOutput("sensitivity_wealth_top1");
  const [scen, setScen] = useState("B");
  const m = { unit: "% de la richesse mondiale", period: "2027-2056", source: "Modèle W(i,t) GFIC ; départ World Inequality Report 2026", status: "model_output" as const, ...metaFrom(t.data ?? undefined) };
  const rows = t.data?.rows ?? [];
  const cp = [2030, 2040, 2050, 2056].map((y) => {
    const r = rows.find((x) => x.scenario === scen && x.annee === y) ?? {};
    return { annee: String(y), "Top 1 %": r.wealth_top1_p50, "9 % suivants": (r.wealth_top10_p50 ?? 0) - (r.wealth_top1_p50 ?? 0),
      "40 % du milieu": 100 - (r.wealth_top10_p50 ?? 0) - (r.wealth_bottom50_p50 ?? 0), "50 % du bas": r.wealth_bottom50_p50 };
  });
  return (
    <>
      <PageTitle n="04" title="Richesse et inégalités de capital" lead="Qui possède la richesse mondiale et qui capte la croissance future. Modèle W(i,t+1) = W(i,t)·(1+r(i,t)) + S(i,t) + T(i,t) par groupe, avec rendements, épargne, transferts et rentes de l'IA différenciés." />
      <div className="mb-4"><Select label="Scénario" value={scen} onChange={setScen} options={["A", "B", "C", "ensemble"].map((s) => [s, SCEN_LABEL[s]])} /></div>
      {!rows.length ? <Loading error={t.error} /> : (
        <Grid>
          <Card title="Part du top 1 % : médiane par scénario" meta={m}>
            <Lines data={medians(rows, "wealth_top1")} x="annee" refY={{ y: 37, label: "2025 : 37 % (WIR 2026)" }} series={["A", "B", "C"].map((s) => ({ key: s, label: SCEN_LABEL[s], color: SCEN_COLORS[s] }))} />
          </Card>
          <Card title={`Part des 50 % du bas — ${SCEN_LABEL[scen]} (P10-P90)`} meta={m}>
            <Fan data={fanOf(rows, scen, "wealth_bottom50")} scen={scen} refY={{ y: 2, label: "2025 : 2 %" }} />
          </Card>
          <Card title={`Répartition aux points de passage — ${SCEN_LABEL[scen]}`} meta={m}>
            <Bars data={cp} x="annee" series={[{ key: "Top 1 %", label: "Top 1 %", color: "#d4513b" }, { key: "9 % suivants", label: "9 % suivants", color: "#e08a3c" },
              { key: "40 % du milieu", label: "40 % du milieu", color: "#3b6fd4" }, { key: "50 % du bas", label: "50 % du bas", color: "#2f9e6e" }]} />
          </Card>
          <Card title="Sensibilité de la part du top 1 % en 2056 (scénario central)" meta={{ ...m, unit: "% (médiane)", assumptions: "chaque hypothèse varie de ± delta, les autres fixes" }}>
            {!sens.data?.rows ? <Loading error={sens.error} /> : (
              <table className="w-full text-xs"><thead><tr className="text-zinc-500 text-left"><th>Hypothèse</th><th className="text-right">−Δ</th><th className="text-right">Base</th><th className="text-right">+Δ</th></tr></thead>
                <tbody>{sens.data.rows.map((r) => <tr key={r.parameter} className="border-t border-zinc-800"><td className="py-1">{r.parameter} (± {r.delta})</td><td className="text-right">{r.low}</td><td className="text-right">{r.base}</td><td className="text-right">{r.high}</td></tr>)}</tbody></table>
            )}
            <p className="text-[11px] text-zinc-500 mt-2">Liens examinés : concentration ↔ demande (propension à consommer plus faible au sommet), mobilité, accès à l'investissement et propriété des actifs productifs de l'IA.</p>
          </Card>
        </Grid>
      )}
    </>
  );
}
