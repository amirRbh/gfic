"use client";
import { useMemo, useState } from "react";
import { Bubbles, Bars } from "@/components/charts";
import { Card, Grid, Loading, PageTitle, Select } from "@/components/ui";
import { fmt, useApi } from "@/lib/api";
import type { Row } from "@/lib/outputs";

const CLS: Record<string, string> = { systemic_crisis: "Crise systémique", non_systemic_crisis: "Crise non systémique", market_stress: "Stress de marché" };
const COL: Record<string, string> = { systemic_crisis: "#d4513b", non_systemic_crisis: "#3b6fd4", market_stress: "#8a8f98" };
const FIELDS: [string, string][] = [["A_conditions_pre_crise", "A. Conditions avant la crise"], ["B_dette_levier", "B. Dette et levier"],
  ["C_environnement_monetaire_budgetaire", "C. Environnement monétaire et budgétaire"], ["D_valorisations", "D. Valorisations"],
  ["E_vulnerabilites_bancaires", "E. Vulnérabilités bancaires"], ["F_declencheur", "F. Déclencheur"], ["G_mecanismes_transmission", "G. Transmission"],
  ["H_contagion_internationale", "H. Contagion"], ["I_reponses_publiques", "I. Réponses publiques"], ["J_consequences", "J. Conséquences"],
  ["K_repartition_pertes_gains", "K. Répartition des pertes et gains"], ["L_lecons_surveillance", "L. Leçons pour la surveillance"]];

export default function Crises() {
  const all = useApi<Row[]>("/crises");
  const [f, setF] = useState({ region: "", type: "", classification: "", trigger: "", sector: "", transmission: "", minSev: "0" });
  const [sel, setSel] = useState<string[]>(["gfc_us_2007"]);
  const opts = (k: string, arr = false) => {
    const s = new Set<string>();
    (all.data ?? []).forEach((c) => (arr ? (c[k] as string[]).forEach((x) => s.add(x)) : s.add(c[k])));
    return [["", "Tous"], ...[...s].sort().map((x) => [x, CLS[x] ?? x])] as [string, string][];
  };
  const rows = useMemo(() => (all.data ?? []).filter((c) =>
    (!f.region || c.region === f.region) && (!f.type || c.types.includes(f.type)) && (!f.classification || c.classification === f.classification) &&
    (!f.trigger || c.triggers.includes(f.trigger)) && (!f.sector || c.sectors.includes(f.sector)) &&
    (!f.transmission || c.transmission.includes(f.transmission)) && (c.severity ?? 0) >= +f.minSev), [all.data, f]);
  const byType = useMemo(() => {
    const m: Record<string, number> = {};
    rows.forEach((c) => c.types.forEach((t: string) => (m[t] = (m[t] ?? 0) + 1)));
    return Object.entries(m).map(([type, n]) => ({ type, n })).sort((a, b) => b.n - a.n);
  }, [rows]);
  const chosen = (all.data ?? []).filter((c) => sel.includes(c.id));
  const toggle = (id: string) => setSel((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s.slice(-2), id]));
  const set = (k: keyof typeof f) => (v: string) => setF({ ...f, [k]: v });
  return (
    <>
      <PageTitle n="02" title="Atlas des crises 1980-2026" lead="Base documentée des épisodes, classés sans transformer chaque correction en crise systémique. Cliquez sur une bulle ou une ligne pour comparer jusqu'à trois épisodes." />
      {!all.data ? <Loading error={all.error} /> : (
        <>
          <div className="flex flex-wrap gap-3 mb-4">
            <Select label="Région" value={f.region} onChange={set("region")} options={opts("region")} />
            <Select label="Type" value={f.type} onChange={set("type")} options={opts("types", true)} />
            <Select label="Classement" value={f.classification} onChange={set("classification")} options={opts("classification")} />
            <Select label="Déclencheur" value={f.trigger} onChange={set("trigger")} options={opts("triggers", true)} />
            <Select label="Secteur" value={f.sector} onChange={set("sector")} options={opts("sectors", true)} />
            <Select label="Transmission" value={f.transmission} onChange={set("transmission")} options={opts("transmission", true)} />
            <Select label="Sévérité ≥" value={f.minSev} onChange={set("minSev")} options={["0", "3", "5", "7"].map((v) => [v, v])} />
          </div>
          <Grid>
            <Card title={`Chronologie (${rows.length} épisodes)`} meta={{ unit: "sévérité calculée 0-10", period: "1980-2026", source: "Atlas GFIC (Laeven & Valencia 2018 et sources par fiche)", status: "observed",
              assumptions: "borne basse : portée 25 % + classification 20 % + perte de PIB 20 % + coût budgétaire 10 % + baisse des actions 10 % + durée 15 % ; une composante non documentée compte pour zéro" }}>
              <Bubbles data={rows.map((c) => ({ x: c.start_year, y: c.severity ?? 0, z: c.countries.length, name: c.id, color: COL[c.classification] }))} onClick={toggle} />
              <div className="flex gap-4 text-[11px] text-zinc-400">{Object.entries(CLS).map(([k, v]) => <span key={k}><span style={{ color: COL[k] }}>●</span> {v}</span>)}</div>
            </Card>
            <Card title="Fréquence par type" meta={{ unit: "nombre d'épisodes", period: "1980-2026", source: "Atlas GFIC", status: "observed" }}>
              <Bars data={byType} x="type" series={[{ key: "n", label: "Épisodes", color: "#3b6fd4" }]} layout="vertical" height={300} />
            </Card>
          </Grid>
          <div className="h-4" />
          <Card title="Registre filtrable">
            <div className="overflow-x-auto max-h-96">
              <table className="w-full text-xs">
                <thead className="sticky top-0 bg-zinc-900"><tr className="text-zinc-500 text-left"><th className="py-1">Début</th><th>Fin</th><th>Épisode</th><th>Classement</th><th>Région</th><th className="text-right">Sév.</th><th className="text-right">Perte PIB</th><th className="text-right">Coût budg.</th><th className="text-right">Actions</th></tr></thead>
                <tbody>{rows.map((c) => (
                  <tr key={c.id} onClick={() => toggle(c.id)} className={`border-t border-zinc-800 cursor-pointer hover:bg-zinc-800/50 ${sel.includes(c.id) ? "bg-zinc-800" : ""}`}>
                    <td className="py-1 tabular-nums">{c.start_year}</td><td className="tabular-nums">{c.end_year ?? "en cours"}</td><td>{c.name}</td>
                    <td style={{ color: COL[c.classification] }}>{CLS[c.classification]}</td><td>{c.region}</td><td className="text-right tabular-nums">{fmt(c.severity)}</td>
                    <td className="text-right tabular-nums">{c.metrics.output_loss_pct_gdp == null ? "—" : `${c.metrics.output_loss_pct_gdp} %`}</td>
                    <td className="text-right tabular-nums">{c.metrics.fiscal_cost_pct_gdp == null ? "—" : `${c.metrics.fiscal_cost_pct_gdp} %`}</td>
                    <td className="text-right tabular-nums">{c.metrics.equity_drawdown_pct == null ? "—" : `${c.metrics.equity_drawdown_pct} %`}</td>
                  </tr>))}</tbody>
              </table>
            </div>
            <p className="text-[11px] text-zinc-500 mt-2">Pertes de PIB et coûts budgétaires : Laeven & Valencia (2018), saisis à contrôler contre le fichier FMI (statut « lv2018_recalled ») ; baisses boursières à contrôler contre les séries de prix.</p>
          </Card>
          <div className="h-4" />
          <Card title="Analyse comparative">
            <div className="overflow-x-auto">
              <table className="w-full text-xs align-top">
                <thead><tr className="text-left text-zinc-400"><th className="w-48" />{chosen.map((c) => <th key={c.id} className="p-2 font-semibold text-zinc-100">{c.name} ({c.start_year})</th>)}</tr></thead>
                <tbody>{FIELDS.map(([k, label]) => (
                  <tr key={k} className="border-t border-zinc-800"><td className="p-2 text-zinc-500">{label}</td>{chosen.map((c) => <td key={c.id} className="p-2 text-zinc-300">{c[k]}</td>)}</tr>))}
                  <tr className="border-t border-zinc-800"><td className="p-2 text-zinc-500">Sources</td>{chosen.map((c) => <td key={c.id} className="p-2 text-zinc-500">{c.sources.join(" ; ")}</td>)}</tr>
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </>
  );
}
