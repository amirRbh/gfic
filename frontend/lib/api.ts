"use client";
import { useEffect, useState } from "react";

export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Load<T> = { data: T | null; error: string | null; loading: boolean };

export function useApi<T>(path: string | null, init?: RequestInit, deps: unknown[] = []): Load<T> {
  const [s, set] = useState<Load<T>>({ data: null, error: null, loading: !!path });
  useEffect(() => {
    if (!path) return;
    let live = true;
    set((p) => ({ ...p, loading: true }));
    fetch(`${API}${path}`, init)
      .then(async (r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((d) => live && set({ data: d, error: null, loading: false }))
      .catch((e) => live && set({ data: null, error: String(e.message ?? e), loading: false }));
    return () => {
      live = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, ...deps]);
  return s;
}

export const fmt = (v: number | null | undefined, d = 1) =>
  v === null || v === undefined || Number.isNaN(v) ? "—" : v.toLocaleString("fr-FR", { maximumFractionDigits: d, minimumFractionDigits: d });

export const SCEN_COLORS: Record<string, string> = { A: "#2f9e6e", B: "#3b6fd4", C: "#d4513b", ensemble: "#8a8f98", "Pondéré": "#8a8f98" };
export const SCEN_LABEL: Record<string, string> = { A: "A — Optimiste", B: "B — Central", C: "C — Pessimiste", ensemble: "Ensemble (transitions)" };
