"use client";

import { Bar, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { UnloadEvent } from "@/lib/types";
import { num } from "@/lib/format";

export default function UnloadChart({ events }: { events: UnloadEvent[] }) {
  const data = events.map((e, i) => ({
    name: `E${i + 1}`,
    t: e.t_start,
    pad: e.pad_id,
    observado: e.duration_h,
    planificado: e.believed_unload_h,
    over: e.duration_h > e.believed_unload_h + 1e-9,
  }));
  const maxV = Math.max(0.5, ...data.map((d) => Math.max(d.observado, d.planificado)));
  const top = Math.ceil(maxV * 2) / 2;
  const step = top <= 1.5 ? 0.25 : 0.5;
  const ticks = Array.from({ length: Math.round(top / step) + 1 }, (_, i) => +(i * step).toFixed(2));

  return (
    <div className="h-[170px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 6, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid stroke="#e2e8f0" vertical={false} />
          <XAxis
            dataKey="name"
            tick={{ fontSize: 10, fill: "#64748b" }}
            tickLine={false}
            axisLine={{ stroke: "#cbd5e1" }}
          />
          <YAxis
            width={52}
            tick={{ fontSize: 10, fill: "#64748b" }}
            tickLine={false}
            axisLine={false}
            domain={[0, top]}
            ticks={ticks}
            tickFormatter={(v: number) => `${v.toLocaleString("es-AR", { maximumFractionDigits: 2 })} h`}
          />
          <Tooltip
            cursor={{ fill: "rgba(11,58,83,0.05)" }}
            contentStyle={{ fontSize: 11, borderRadius: 4, borderColor: "#cbd5e1", padding: "4px 8px" }}
            labelFormatter={(label, payload) => {
              const p = payload?.[0]?.payload as { t: number; pad: number } | undefined;
              return p ? `${label} · inicio ${num(p.t, 2)} h · pad P${p.pad}` : String(label);
            }}
            formatter={(value, name) => [`${num(Number(value), 2)} h`, name === "observado" ? "Observado" : "Planificado"]}
          />
          <Legend
            iconSize={8}
            wrapperStyle={{ fontSize: 11, color: "#475569" }}
            formatter={(v) => (v === "observado" ? "Observado (duration_h)" : "Planificado (believed_unload_h)")}
          />
          <Bar dataKey="observado" fill="#0B3A53" barSize={14} radius={[2, 2, 0, 0]} isAnimationActive={false} />
          <Line
            dataKey="planificado"
            type="stepAfter"
            stroke="#94a3b8"
            strokeWidth={2}
            strokeDasharray="5 3"
            dot={false}
            isAnimationActive={false}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
