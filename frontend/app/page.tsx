"use client";
import { Card, Grid, Loading, PageTitle } from "@/components/ui";
import { Lines } from "@/components/charts";
import { fmt, SCEN_COLORS, SCEN_LABEL, useApi } from "@/lib/api";
import { medians, metaFrom, useOutput, type Row } from "@/lib/outputs";

type Seed = { id: string; value: number; unit: string; status: string; observation_period: string; published: string; source: string; url: string };
const KPIS = ["global_debt_usd", "global_gov_debt_gdp", "imf_global_private_debt_gdp_2024", "world_gdp_growth_2026", "world_inflation_2026",
  "us_fed_funds_upper", "global_wealth_share_top10", "global_wealth_share_bottom50"];

export default function Overview() {
  const seeds = useApi<Seed[]>("/seeds");
  const status = useApi<{ provenance: Row[]; quality: Row }>("/data-status");
  const traj = useOutput("scenario_trajectories");
  const val = useOutput("validation");
  return (
    <>
      <PageTitle n="01" title="Vue d'ensemble" lead="Où en est le système financier mondial fin 2026, d'où viennent les chiffres, et ce que les trois scénarios impliquent d'ici 2056." />
      <Card title="Indicateurs de départ (observations sourcées)" meta={{ unit: "voir chaque carte", period: "2024-2026", source: "FMI, IIF, FOMC, World Inequality Lab", status: "observed" }}>
        {!seeds.data ? <Loading error={seeds.error} /> : (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {seeds.data.filter((s) => KPIS.includes(s.id)).map((s) => (
              <a key={s.id} href={s.url} target="_blank" rel="noreferrer" className="border border-zinc-800 rounded p-3 hover:border-zinc-600">
                <div className="text-2xl font-semibold text-zinc-50 tabular-nums">{fmt(s.value, s.value % 1 ? 1 : 0)}</div>
                <div className="text-[11px] text-zinc-400">{s.unit}</div>
                <div className="text-[10px] text-zinc-500 mt-1">{s.observation_period} · {s.source}</div>
              </a>
            ))}
          </div>
        )}
      </Card>
      <div className="h-4" />
      <Grid>
        <Card title="Probabilité cumulée d'au moins une crise systémique mondiale" meta={{ unit: "probabilité", period: "2027-2056", source: "Moteur de scénarios GFIC", status: "model_output", ...metaFrom(traj.data ?? undefined) }}>
          {!traj.data?.rows?.length ? <Loading error={traj.error} /> : (
            <Lines data={medians(traj.data.rows, "crisis_cum", ["A", "B", "C", "ensemble"], "mean")} x="annee" yFmt={(v) => `${Math.round(v * 100)} %`}
              series={["A", "B", "C", "ensemble"].map((s) => ({ key: s, label: SCEN_LABEL[s], color: SCEN_COLORS[s], dashed: s === "ensemble" }))} />
          )}
        </Card>
        <Card title="Dette publique mondiale (médiane)" meta={{ unit: "% du PIB", period: "2027-2056", source: "Moteur GFIC ; départ IIF (95,1 %)", status: "model_output", ...metaFrom(traj.data ?? undefined) }}>
          {!traj.data?.rows?.length ? <Loading error={traj.error} /> : (
            <Lines data={medians(traj.data.rows, "public_debt")} x="annee" refY={{ y: 100, label: "100 % (FMI : atteint en 2029)" }}
              series={["A", "B", "C", "ensemble"].map((s) => ({ key: s, label: SCEN_LABEL[s], color: SCEN_COLORS[s], dashed: s === "ensemble" }))} />
          )}
        </Card>
        <Card title="Contrôles de validation contre les projections officielles" meta={{ unit: "points", period: "2027-2029", source: "FMI WEO octobre 2026, Fiscal Monitor avril 2026", status: "model_output" }}>
          {!val.data?.rows ? <Loading error={val.error} /> : (
            <table className="w-full text-xs"><thead><tr className="text-zinc-500 text-left"><th className="py-1">Contrôle</th><th className="text-right">Modèle</th><th className="text-right">Référence</th><th className="text-right">Écart</th></tr></thead>
              <tbody>{val.data.rows.map((v) => (<tr key={v.controle} className="border-t border-zinc-800"><td className="py-1 pr-2">{v.controle}</td><td className="text-right tabular-nums">{fmt(v.modele)}</td><td className="text-right tabular-nums">{fmt(v.reference)}</td><td className="text-right tabular-nums">{fmt(v.ecart, 2)}</td></tr>))}</tbody></table>
          )}
        </Card>
        <Card title="État de l'infrastructure de données" meta={{ unit: "appels / séries", period: "dernière ingestion", source: "registre de provenance", status: "observed" }}>
          {!status.data ? <Loading error={status.error} /> : (
            <>
              <table className="w-full text-xs"><thead><tr className="text-zinc-500 text-left"><th>Source</th><th>Statut</th><th className="text-right">Appels</th></tr></thead>
                <tbody>{status.data.provenance.map((p, i) => (<tr key={i} className="border-t border-zinc-800"><td className="py-1">{p.source_id}</td><td className={p.status === "ok" ? "text-emerald-400" : "text-amber-400"}>{p.status}</td><td className="text-right tabular-nums">{p.calls}</td></tr>))}</tbody></table>
              <p className="text-[11px] text-zinc-500 mt-2">{status.data.quality.series} séries notées, {status.data.quality.usable} utilisables dans les calculs critiques. Les sources bloquées s'affichent telles quelles : rien n'est remplacé par une valeur inventée.</p>
            </>
          )}
        </Card>
      </Grid>
    </>
  );
}
