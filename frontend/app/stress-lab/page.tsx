"use client";
import { useState } from "react";
import { Fan } from "@/components/charts";
import { Card, Grid, PageTitle, Select } from "@/components/ui";
import { API, SCEN_LABEL } from "@/lib/api";

const PARAMS: [string, string, number, number, number][] = [
  ["real_rate", "Taux réel de long terme (%)", -1, 5, 0.1], ["primary_balance", "Solde primaire (% PIB)", -6, 3, 0.1],
  ["tfp_base", "PGF hors IA (%/an)", 0, 2, 0.1], ["inflation_target", "Inflation d'ancrage (%)", 1, 8, 0.1],
  ["crisis_multiplier", "Multiplicateur de risque de crise", 0.2, 3, 0.1], ["energy_price", "Prix réel du pétrole (USD)", 30, 200, 5],
  ["wealth_tax_top1", "Impôt sur le patrimoine du top 1 % (%/an)", 0, 3, 0.1],
];
const VARS: [string, string][] = [["public_debt", "Dette publique (% PIB)"], ["growth", "Croissance (%)"], ["wealth_top1", "Part du top 1 % (%)"],
  ["inflation", "Inflation (%)"], ["real_rate", "Taux réel (%)"], ["gdp_index", "PIB (2026 = 100)"]];

type Q = Record<string, Record<string, number[]>>;

export default function StressLab() {
  const [regime, setRegime] = useState("B");
  const [ov, setOv] = useState<Record<string, number>>({});
  const [v, setV] = useState("public_debt");
  const [res, setRes] = useState<{ years: number[]; quantiles: Q } | null>(null);
  const [busy, setBusy] = useState(false);
  const run = async () => {
    setBusy(true);
    const r = await fetch(`${API}/scenarios/run`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ regime, overrides: ov, n_sims: 1000 }) });
    setRes(await r.json());
    setBusy(false);
  };
  const data = res ? res.years.map((y, i) => ({ annee: y, p10: res.quantiles[v].p10[i], p50: res.quantiles[v].p50[i], p90: res.quantiles[v].p90[i] })) : [];
  return (
    <>
      <PageTitle n="10" title="Laboratoire de stress" lead="Modifiez les hypothèses d'un scénario et relancez 1 000 simulations : les résultats sont des sorties de modèle conditionnelles aux valeurs saisies." />
      <Grid>
        <Card title="Hypothèses">
          <div className="flex flex-col gap-3">
            <Select label="Scénario de départ" value={regime} onChange={(r) => { setRegime(r); setOv({}); }} options={["A", "B", "C"].map((s) => [s, SCEN_LABEL[s]])} />
            {PARAMS.map(([k, l, lo, hi, step]) => (
              <label key={k} className="text-xs text-zinc-400">
                <div className="flex justify-between"><span>{l}</span><span className="tabular-nums text-zinc-100">{ov[k] ?? "registre"}</span></div>
                <input type="range" min={lo} max={hi} step={step} value={ov[k] ?? (lo + hi) / 2} onChange={(e) => setOv({ ...ov, [k]: +e.target.value })} className="w-full" />
              </label>
            ))}
            <div className="flex gap-2">
              <button onClick={run} disabled={busy} className="text-xs bg-zinc-100 text-zinc-900 rounded px-3 py-1.5 font-medium">{busy ? "Simulation…" : "Simuler"}</button>
              <button onClick={() => setOv({})} className="text-xs border border-zinc-700 rounded px-3 py-1.5">Revenir au registre</button>
            </div>
          </div>
        </Card>
        <Card title="Résultat" meta={{ unit: VARS.find((x) => x[0] === v)![1], period: "2027-2056", source: "Moteur GFIC (POST /scenarios/run)", status: "model_output", assumptions: Object.keys(ov).length ? JSON.stringify(ov) : "registre par défaut" }}>
          <Select label="Variable" value={v} onChange={setV} options={VARS} />
          {res ? <Fan data={data} scen={regime} /> : <p className="text-xs text-zinc-500 mt-3">Lancez une simulation.</p>}
        </Card>
      </Grid>
    </>
  );
}
