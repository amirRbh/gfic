"use client";
import { useApi } from "./api";

export type Row = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
export type Output = { rows: Row[]; meta?: Row; status?: string; message?: string };

export function useOutput(name: string) {
  return useApi<Output>(`/outputs/${name}`);
}

/** Extrait l'éventail d'une variable pour un scénario depuis scenario_trajectories. */
export function fanOf(rows: Row[], scen: string, v: string) {
  return rows.filter((r) => r.scenario === scen).map((r) => ({ annee: r.annee, p10: r[`${v}_p10`], p50: r[`${v}_p50`], p90: r[`${v}_p90`] }));
}

/** Médianes de plusieurs scénarios côte à côte, une ligne par année. */
export function medians(rows: Row[], v: string, scens = ["A", "B", "C", "ensemble"], stat = "p50") {
  const by: Record<number, Row> = {};
  for (const r of rows) if (scens.includes(r.scenario)) (by[r.annee] ??= { annee: r.annee })[r.scenario] = r[`${v}_${stat}`];
  return Object.values(by);
}

export const metaFrom = (o?: Output, extra = "") => ({
  updated: o?.meta?.generated_at?.slice(0, 10),
  assumptions: `registre ${o?.meta?.assumptions_version ?? "?"} (sha ${o?.meta?.assumptions_sha ?? "?"}), ${o?.meta?.n_sims ?? "?"} simulations${extra}`,
});
