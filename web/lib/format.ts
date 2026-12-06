const toNum = (v: number | string | null | undefined): number | null => {
  if (v === null || v === undefined || v === "") return null;
  const n = typeof v === "string" ? Number(v) : v;
  return Number.isFinite(n) ? n : null;
};

export const num = (v: number | string | null | undefined, digits = 0): string => {
  const n = toNum(v);
  if (n === null) return "—";
  return new Intl.NumberFormat("es-AR", { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(n);
};

export const usd = (v: number | string | null | undefined): string => {
  const s = num(v, 0);
  return s === "—" ? s : `USD ${s}`;
};

export const pct = (v: number | string | null | undefined, digits = 1): string => {
  const n = toNum(v);
  return n === null ? "—" : `${num(n * 100, digits)}%`;
};

export const hours = (v: number | null | undefined, digits = 2): string => {
  const s = num(v, digits);
  return s === "—" ? s : `${s} h`;
};

export const signed = (v: number, digits = 0): string => `${v > 0 ? "+" : ""}${num(v, digits)}`;
