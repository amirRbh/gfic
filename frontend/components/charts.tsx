"use client";
import { Area, Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Scatter,
  ScatterChart, Tooltip, XAxis, YAxis, ZAxis } from "recharts";
import { fmt, SCEN_COLORS } from "@/lib/api";

const axis = { stroke: "#71717a", fontSize: 11 };
const tip = { contentStyle: { background: "#18181b", border: "1px solid #3f3f46", fontSize: 12 }, labelStyle: { color: "#e4e4e7" } };

export function Lines({ data, x, series, height = 260, refY, yFmt = (v: number) => fmt(v, 0) }: {
  data: Record<string, number | string>[]; x: string; series: { key: string; label: string; color: string; dashed?: boolean }[];
  height?: number; refY?: { y: number; label: string }; yFmt?: (v: number) => string;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
        <CartesianGrid stroke="#27272a" />
        <XAxis dataKey={x} {...axis} />
        <YAxis {...axis} tickFormatter={yFmt} width={48} />
        <Tooltip {...tip} formatter={(v: number) => fmt(v, 1)} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {refY && <ReferenceLine y={refY.y} stroke="#a1a1aa" strokeDasharray="4 3" label={{ value: refY.label, fill: "#a1a1aa", fontSize: 10, position: "insideTopLeft" }} />}
        {series.map((s) => (
          <Line key={s.key} dataKey={s.key} name={s.label} stroke={s.color} dot={false} strokeWidth={2} strokeDasharray={s.dashed ? "5 4" : undefined} isAnimationActive={false} />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}

/** Éventail P10-P90 + médiane pour un scénario. */
export function Fan({ data, scen, height = 280, refY }: { data: { annee: number; p10: number; p50: number; p90: number }[]; scen: string; height?: number; refY?: { y: number; label: string } }) {
  const d = data.map((r) => ({ ...r, band: [r.p10, r.p90] }));
  const c = SCEN_COLORS[scen] ?? "#8a8f98";
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ComposedChart data={d} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
        <CartesianGrid stroke="#27272a" />
        <XAxis dataKey="annee" {...axis} />
        <YAxis {...axis} width={48} tickFormatter={(v) => fmt(v, 0)} />
        <Tooltip {...tip} formatter={(v: number | number[]) => (Array.isArray(v) ? `${fmt(v[0])} – ${fmt(v[1])}` : fmt(v))} />
        {refY && <ReferenceLine y={refY.y} stroke="#a1a1aa" strokeDasharray="4 3" label={{ value: refY.label, fill: "#a1a1aa", fontSize: 10, position: "insideTopLeft" }} />}
        <Area dataKey="band" name="P10 – P90" stroke="none" fill={c} fillOpacity={0.18} isAnimationActive={false} />
        <Line dataKey="p50" name="Médiane" stroke={c} dot={false} strokeWidth={2} isAnimationActive={false} />
      </ComposedChart>
    </ResponsiveContainer>
  );
}

export function Bars({ data, x, series, height = 240, layout = "horizontal" }: {
  data: Record<string, number | string>[]; x: string; series: { key: string; label: string; color: string }[]; height?: number; layout?: "horizontal" | "vertical";
}) {
  const vertical = layout === "vertical";
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout={layout} margin={{ top: 8, right: 12, bottom: 0, left: vertical ? 90 : 0 }}>
        <CartesianGrid stroke="#27272a" />
        {vertical ? <XAxis type="number" {...axis} /> : <XAxis dataKey={x} {...axis} />}
        {vertical ? <YAxis type="category" dataKey={x} {...axis} width={150} /> : <YAxis {...axis} width={48} />}
        <Tooltip {...tip} formatter={(v: number) => fmt(v, 1)} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {series.map((s) => <Bar key={s.key} dataKey={s.key} name={s.label} fill={s.color} isAnimationActive={false} />)}
      </BarChart>
    </ResponsiveContainer>
  );
}

export function Bubbles({ data, height = 320, onClick }: { data: { x: number; y: number; z: number; name: string; color: string }[]; height?: number; onClick?: (n: string) => void }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ScatterChart margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
        <CartesianGrid stroke="#27272a" />
        <XAxis type="number" dataKey="x" name="Année" domain={[1979, 2027]} {...axis} />
        <YAxis type="number" dataKey="y" name="Sévérité" domain={[0, 10]} {...axis} width={36} />
        <ZAxis type="number" dataKey="z" range={[30, 400]} />
        <Tooltip {...tip} cursor={{ strokeDasharray: "3 3" }} formatter={(v: number, n: string) => [fmt(v, n === "Année" ? 0 : 1), n]}
          labelFormatter={() => ""} />
        {["#d4513b", "#3b6fd4", "#8a8f98"].map((col) => (
          <Scatter key={col} data={data.filter((d) => d.color === col)} fill={col} onClick={(p: { name?: string }) => p?.name && onClick?.(p.name)} />
        ))}
      </ScatterChart>
    </ResponsiveContainer>
  );
}
