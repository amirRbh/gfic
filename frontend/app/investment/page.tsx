"use client";
import { useState } from "react";
import { Card, Loading, PageTitle } from "@/components/ui";
import { fmt, useApi } from "@/lib/api";
import type { Row } from "@/lib/outputs";

export default function Investment() {
  const [w, setW] = useState({ a: 20, b: 50, c: 30 });
  const th = useApi<Row[]>(`/investment?a=${w.a}&b=${w.b}&c=${w.c}`, undefined, [w.a, w.b, w.c]);
  return (
    <>
      <PageTitle n="12" title="Intelligence d'investissement" lead="Thèses conditionnelles aux scénarios : mécanisme, données, dépendance aux scénarios, valorisation, risques, contre-arguments et confiance. Croissance structurelle ≠ valorisation attrayante. Aucun signal d'achat ou de vente." />
      <Card title="Poids des scénarios (jugement)">
        <div className="flex flex-wrap gap-6 text-xs">
          {(["a", "b", "c"] as const).map((k) => (
            <label key={k} className="flex items-center gap-2 text-zinc-400">{k.toUpperCase()}
              <input type="range" min={0} max={100} value={w[k]} onChange={(e) => setW({ ...w, [k]: +e.target.value })} />
              <span className="tabular-nums text-zinc-100 w-8">{w[k]}</span></label>))}
        </div>
      </Card>
      <div className="h-4" />
      {!th.data ? <Loading error={th.error} /> : (
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
          {th.data.map((t) => (
            <Card key={t.id} title={t.asset_class} meta={{ unit: "pertinence conditionnelle −2…+2", period: "2027-2056", source: "research/theses.yaml", status: "assumption", assumptions: `confiance dans le mécanisme : ${t.confidence}` }}>
              <div className="flex gap-4 text-xs mb-2">
                <span>Pertinence : <b className={t.conditional_relevance >= 0 ? "text-emerald-400" : "text-red-400"}>{fmt(t.conditional_relevance, 2)}</b></span>
                <span className="text-zinc-500">A {t.scenario_dependency.A} · B {t.scenario_dependency.B} · C {t.scenario_dependency.C}</span>
              </div>
              <dl className="text-xs grid grid-cols-[110px_1fr] gap-y-1.5">
                <dt className="text-zinc-500">Mécanisme</dt><dd>{t.mechanism}</dd>
                <dt className="text-zinc-500">Données</dt><dd className="font-mono text-[10px]">{t.supporting_indicators.join(", ")}</dd>
                <dt className="text-zinc-500">Valorisation</dt><dd>{t.valuation}</dd>
                <dt className="text-zinc-500">Risques</dt><dd>{t.risks.join(" ; ")}</dd>
                <dt className="text-zinc-500">Contre-arguments</dt><dd>{t.counterarguments.join(" ; ")}</dd>
              </dl>
            </Card>
          ))}
        </div>
      )}
    </>
  );
}
