"use client";
import { useState } from "react";
import { Lines } from "@/components/charts";
import { Card, Grid, Loading, PageTitle, Select } from "@/components/ui";
import { metaFrom, useOutput, type Row } from "@/lib/outputs";

const C = { A: "#2f9e6e", B: "#3b6fd4", C: "#d4513b" } as Record<string, string>;
const METRICS: [string, string, string][] = [["adoption", "Adoption de l'IA", "fraction 0-1"], ["tfp_growth", "Croissance de la PGF", "% a/a"],
  ["labor_share", "Part du travail", "fraction du revenu"], ["tech_unemployment_pp", "Chômage technologique additionnel", "points de %"],
  ["profit_share", "Part des profits", "fraction du revenu"], ["fiscal_revenue_index", "Recettes fiscales (indice)", "2026 = 100"]];

export default function Tech() {
  const t = useOutput("tech_pathways");
  const [m, setM] = useState("adoption");
  const rows = t.data?.rows ?? [];
  const by: Record<number, Row> = {};
  rows.forEach((r) => ((by[r.annee] ??= { annee: r.annee })[r.voie] = r[m]));
  const labels = Object.fromEntries(rows.map((r) => [r.voie, r.libelle]));
  const meta = METRICS.find((x) => x[0] === m)!;
  return (
    <>
      <PageTitle n="05" title="Technologie et productivité" lead="Trois trajectoires d'adoption : gains diffus (A), adoption inégale et concentration du capital (B), automatisation disruptive (C). L'exposition d'un emploi à l'IA n'est pas sa destruction : le modèle applique un taux de déplacement et une réabsorption annuelle." />
      <div className="mb-4"><Select label="Indicateur" value={m} onChange={setM} options={METRICS.map(([k, l]) => [k, l])} /></div>
      {!rows.length ? <Loading error={t.error} /> : (
        <Grid>
          <Card title={`${meta[1]} selon la trajectoire`} meta={{ unit: meta[2], period: "2027-2056", source: "Modèle M4 GFIC", status: "model_output", ...metaFrom(t.data ?? undefined),
            assumptions: "PGF : Acemoglu (2024) à Goldman Sachs (2023) ; exposition : Cazzaniga et al. (FMI 2024) ; voir research/assumptions.yaml" }}>
            <Lines data={Object.values(by)} x="annee" yFmt={(v) => (Math.abs(v) < 2 ? v.toFixed(2) : v.toFixed(0))} series={["A", "B", "C"].map((v) => ({ key: v, label: labels[v] ?? v, color: C[v] }))} />
          </Card>
          <Card title="Effets par trajectoire en 2056" meta={{ unit: "voir colonnes", period: "2056", source: "Modèle M4 GFIC", status: "model_output" }}>
            <table className="w-full text-xs"><thead><tr className="text-zinc-500 text-left"><th>Trajectoire</th><th className="text-right">Adoption</th><th className="text-right">PGF</th><th className="text-right">Part travail</th><th className="text-right">Recettes</th></tr></thead>
              <tbody>{rows.filter((r) => r.annee === 2056).map((r) => (
                <tr key={r.voie} className="border-t border-zinc-800"><td className="py-1">{r.libelle}</td><td className="text-right">{r.adoption.toFixed(2)}</td><td className="text-right">{r.tfp_growth.toFixed(2)} %</td><td className="text-right">{r.labor_share.toFixed(3)}</td><td className="text-right">{r.fiscal_revenue_index.toFixed(0)}</td></tr>))}</tbody></table>
            <p className="text-[11px] text-zinc-500 mt-2">Effets sur le PIB, les salaires, les profits, la concentration de la richesse et les valorisations : voir le moteur 2056 (chaque scénario embarque sa trajectoire technologique).</p>
          </Card>
        </Grid>
      )}
    </>
  );
}
