"use client";
import { useState } from "react";
import { Lines } from "@/components/charts";
import { Card, Grid, Loading, Missing, PageTitle, Select } from "@/components/ui";
import { API, fmt, useApi } from "@/lib/api";
import { metaFrom, useOutput, type Row } from "@/lib/outputs";

const PAL = ["#e4e4e7", "#d4513b", "#e08a3c", "#c9b03a", "#8bc34a", "#3b6fd4", "#9b59b6", "#16a085", "#e91e63", "#795548"];

export default function Debt() {
  const st = useOutput("debt_stress_tests");
  const [form, setForm] = useState({ d0: 110, r_eff0: 3, maturity: 7, growth: 1.5, inflation: 2, market_rate: 4.5, primary_balance: -1, fx_share: 0, years: 15 });
  const [res, setRes] = useState<Record<string, { label: string; debt: number[] }> | null>(null);
  const [country, setCountry] = useState("USA");
  const ser = useApi<Row>(`/series/gov_debt_gdp/${country}`, undefined, [country]);
  const tests = st.data?.rows ? [...new Set(st.data.rows.map((r) => r.test as string))] : [];
  const byYear: Record<number, Row> = {};
  st.data?.rows?.forEach((r) => ((byYear[r.annee] ??= { annee: r.annee })[r.test] = r.dette_pib));
  const run = async () => {
    const r = await fetch(`${API}/debt/stress`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(form) });
    setRes(await r.json());
  };
  const resRows = res ? res.base.debt.map((_, i) => Object.fromEntries([["annee", 2027 + i], ...Object.entries(res).map(([k, v]) => [k, v.debt[i]])])) : [];
  return (
    <>
      <PageTitle n="03" title="Moniteur de la dette mondiale" lead="Identité de la dette d(t) = (1+r)/(1+g)·d(t−1) − pb + sfa, stress tests du cadre FMI et soutenabilité. Un ratio de dette élevé n'est pas en soi insoutenable : maturité, devise, base d'investisseurs et capacité budgétaire comptent." />
      <Grid>
        <Card title="Dette publique mondiale : scénario central et 9 stress tests" meta={{ unit: "% du PIB", period: "2027-2056", source: "Moteur de dette GFIC autour de la médiane du scénario B", status: "model_output", ...metaFrom(st.data ?? undefined, " ; maturité 7 ans, 10 % en devises (hypothèses)") }}>
          {!st.data?.rows?.length ? <Loading error={st.error} /> : (
            <Lines data={Object.values(byYear)} x="annee" height={320} refY={{ y: 100, label: "100 %" }}
              series={tests.map((t, i) => ({ key: t, label: t, color: PAL[i % PAL.length], dashed: t === "base" }))} />
          )}
        </Card>
        <Card title="Laboratoire d'un pays (paramètres saisis)" meta={{ unit: "% du PIB", period: `${form.years} ans`, source: "Moteur de dette GFIC", status: "assumption", assumptions: "valeurs saisies ci-dessous" }}>
          <div className="grid grid-cols-3 gap-2 text-xs mb-3">
            {(Object.keys(form) as (keyof typeof form)[]).map((k) => (
              <label key={k} className="flex flex-col gap-1 text-zinc-400">{k}
                <input type="number" step="0.1" value={form[k]} onChange={(e) => setForm({ ...form, [k]: +e.target.value })} className="bg-zinc-950 border border-zinc-700 rounded px-2 py-1 text-zinc-100" />
              </label>))}
          </div>
          <button onClick={run} className="text-xs bg-zinc-100 text-zinc-900 rounded px-3 py-1.5 font-medium">Lancer les stress tests</button>
          {res && <Lines data={resRows} x="annee" height={260} series={Object.keys(res).map((t, i) => ({ key: t, label: t, color: PAL[i % PAL.length], dashed: t === "base" }))} />}
        </Card>
        <Card title="Dette publique observée par pays" meta={{ unit: "% du PIB", period: "1980+", source: "FMI WEO (GGXWDG_NGDP)", status: ser.data?.status === "ok" ? "observed" : "missing" }}>
          <Select label="Pays" value={country} onChange={setCountry} options={["USA", "JPN", "FRA", "ITA", "GBR", "CHN", "DEU", "BRA", "IND"].map((c) => [c, c])} />
          {!ser.data ? <Loading error={ser.error} /> : ser.data.status !== "ok" ? (
            <Missing what={`dette publique de ${country}`} why="L'API du FMI n'a pas encore été ingérée (hôte non autorisé dans l'environnement d'ingestion)." next="autoriser www.imf.org puis lancer `make ingest`." />
          ) : (
            <Lines data={(ser.data.points as Row[]).map((p) => ({ annee: p.date.slice(0, 4), v: p.value }))} x="annee" series={[{ key: "v", label: country, color: "#3b6fd4" }]} />
          )}
        </Card>
        <Card title="Lecture" meta={{ unit: "—", period: "—", source: "méthodologie GFIC", status: "assumption" }}>
          <ul className="text-xs text-zinc-300 space-y-1.5 list-disc pl-4">
            <li>Le solde primaire stabilisant = d(t−1)·(r − g)/(1 + g) : quand r dépasse g, il faut un excédent pour stabiliser.</li>
            <li>Le taux effectif rejoint le taux de marché au rythme du renouvellement (1/maturité) : un choc de taux met des années à se transmettre.</li>
            <li>Le besoin de financement brut (déficit + amortissements) mesure le risque de refinancement : au-delà de 15 à 20 % du PIB, le FMI considère le risque comme élevé.</li>
            <li>Valeur finale du test combiné : {fmt(st.data?.rows?.filter((r) => r.test === "choc_combine").at(-1)?.dette_pib)} % du PIB en 2056.</li>
          </ul>
        </Card>
      </Grid>
    </>
  );
}
