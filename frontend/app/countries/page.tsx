"use client";
import { useState } from "react";
import { Lines } from "@/components/charts";
import { Card, Grid, Loading, Missing, PageTitle, Select } from "@/components/ui";
import { fmt, useApi } from "@/lib/api";
import type { Row } from "@/lib/outputs";

const COUNTRIES = ["USA", "CHN", "JPN", "DEU", "FRA", "GBR", "ITA", "IND", "BRA", "SAU", "ARE", "ZAF", "NGA", "MEX", "ARG", "TUR", "KOR", "IDN"];

export default function Countries() {
  const cat = useApi<Row[]>("/catalogue");
  const [c, setC] = useState("FRA");
  const [ind, setInd] = useState("co2_per_gdp");
  const ser = useApi<Row>(`/series/${ind}/${c}`, undefined, [ind, c]);
  const meta = cat.data?.find((x) => x.id === ind);
  return (
    <>
      <PageTitle n="07" title="Intelligence pays" lead="Profil comparable par pays : chaque indicateur du catalogue, avec sa provenance et son score de qualité. Une série non ingérée s'affiche comme manquante." />
      <div className="flex flex-wrap gap-3 mb-4">
        <Select label="Pays" value={c} onChange={setC} options={COUNTRIES.map((x) => [x, x])} />
        {cat.data && <Select label="Indicateur" value={ind} onChange={setInd} options={cat.data.map((x) => [x.id, `${x.family}. ${x.name}`])} />}
      </div>
      <Grid>
        <Card title={meta?.name ?? ind} meta={{ unit: meta?.unit ?? "—", period: meta?.history ?? "—", source: meta?.primary_source ?? "—",
          updated: ser.data?.quality?.computed_at?.slice(0, 10), status: ser.data?.status === "ok" ? "observed" : "missing" }}>
          {!ser.data ? <Loading error={ser.error} /> : ser.data.status !== "ok" ? (
            <Missing what={`${meta?.name ?? ind} — ${c}`} why={`Source « ${meta?.retrieval?.connector} » non ingérée (accès réseau non autorisé ou fichier non déposé).`} next="autoriser les domaines listés dans docs/00_audit.md puis `make ingest`." />
          ) : (
            <Lines data={(ser.data.points as Row[]).map((p) => ({ date: p.date.slice(0, 4), v: p.value }))} x="date" series={[{ key: "v", label: c, color: "#3b6fd4" }]} yFmt={(v) => fmt(v, 2)} />
          )}
        </Card>
        <Card title="Fiche de l'indicateur et qualité">
          {meta && (
            <dl className="text-xs grid grid-cols-[120px_1fr] gap-y-1.5">
              <dt className="text-zinc-500">Définition</dt><dd>{meta.definition}</dd>
              <dt className="text-zinc-500">Interprétation</dt><dd>{meta.interpretation}</dd>
              <dt className="text-zinc-500">Formule</dt><dd>{meta.formula}</dd>
              <dt className="text-zinc-500">Accès</dt><dd className="font-mono text-[11px]">{meta.retrieval.connector} / {meta.retrieval.code}</dd>
              <dt className="text-zinc-500">Limites</dt><dd>{meta.limitations}</dd>
              <dt className="text-zinc-500">Score qualité</dt><dd>{ser.data?.quality ? `${ser.data.quality.score}/100 (${ser.data.quality.usable_critical ? "utilisable" : "exclu des calculs critiques"}) ${ser.data.quality.issues || ""}` : "—"}</dd>
            </dl>
          )}
        </Card>
      </Grid>
    </>
  );
}
