"use client";
import type { ReactNode } from "react";

export type Status = "observed" | "projection" | "assumption" | "model_output" | "missing";
const STATUS: Record<Status, [string, string]> = {
  observed: ["Historique observé", "bg-emerald-900/40 text-emerald-300 border-emerald-700"],
  projection: ["Projection officielle", "bg-sky-900/40 text-sky-300 border-sky-700"],
  assumption: ["Hypothèse", "bg-amber-900/40 text-amber-300 border-amber-700"],
  model_output: ["Sortie de modèle", "bg-violet-900/40 text-violet-300 border-violet-700"],
  missing: ["Donnée manquante", "bg-zinc-800 text-zinc-400 border-zinc-600"],
};

export function Badge({ status }: { status: Status }) {
  const [label, cls] = STATUS[status];
  return <span className={`text-[10px] uppercase tracking-wide border rounded px-1.5 py-0.5 ${cls}`}>{label}</span>;
}

export type Meta = { unit: string; period: string; source: string; updated?: string; status: Status; assumptions?: string };

/** Carte de graphique : chaque graphique affiche unité, période, source, mise à jour, statut et hypothèses. */
export function Card({ title, meta, children, id }: { title: string; meta?: Meta; children: ReactNode; id?: string }) {
  return (
    <section id={id} className="border border-zinc-800 bg-zinc-900/60 rounded-md p-4 flex flex-col gap-3 min-w-0">
      <header className="flex items-start justify-between gap-3">
        <h3 className="text-sm font-semibold text-zinc-100">{title}</h3>
        {meta && <Badge status={meta.status} />}
      </header>
      <div className="min-w-0">{children}</div>
      {meta && (
        <footer className="text-[11px] text-zinc-500 leading-relaxed border-t border-zinc-800 pt-2">
          <span>Unité : {meta.unit}</span> · <span>Période : {meta.period}</span> · <span>Source : {meta.source}</span>
          {meta.updated && <> · <span>Mise à jour : {meta.updated}</span></>}
          {meta.assumptions && <div className="mt-1 text-zinc-400">Hypothèses : {meta.assumptions}</div>}
        </footer>
      )}
    </section>
  );
}

export function Missing({ what, why, next }: { what: string; why: string; next?: string }) {
  return (
    <div className="border border-dashed border-zinc-700 rounded p-4 text-sm text-zinc-400">
      <div className="font-medium text-zinc-300">Donnée manquante : {what}</div>
      <div className="mt-1">{why}</div>
      {next && <div className="mt-1 text-zinc-500">Pour l'obtenir : {next}</div>}
    </div>
  );
}

export function Loading({ error }: { error?: string | null }) {
  if (error)
    return <Missing what="réponse de l'API" why={`L'API GFIC ne répond pas (${error}).`} next="lancer `make api` puis recharger." />;
  return <div className="h-40 animate-pulse bg-zinc-800/40 rounded" />;
}

export function PageTitle({ n, title, lead }: { n: string; title: string; lead: string }) {
  return (
    <div className="mb-5">
      <div className="text-xs text-zinc-500 font-mono">{n}</div>
      <h1 className="text-xl font-semibold text-zinc-50">{title}</h1>
      <p className="text-sm text-zinc-400 max-w-4xl mt-1">{lead}</p>
    </div>
  );
}

export function Grid({ children, cols = 2 }: { children: ReactNode; cols?: 1 | 2 | 3 }) {
  const c = cols === 3 ? "xl:grid-cols-3 lg:grid-cols-2" : cols === 2 ? "lg:grid-cols-2" : "";
  return <div className={`grid grid-cols-1 ${c} gap-4`}>{children}</div>;
}

export function Select({ value, onChange, options, label }: { value: string; onChange: (v: string) => void; options: [string, string][]; label: string }) {
  return (
    <label className="text-xs text-zinc-400 flex items-center gap-2">
      {label}
      <select className="bg-zinc-900 border border-zinc-700 rounded px-2 py-1 text-zinc-100" value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map(([v, l]) => (
          <option key={v} value={v}>{l}</option>
        ))}
      </select>
    </label>
  );
}
