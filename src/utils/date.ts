// Datas seguem a ISO 8601 com numeração astronômica de anos — a mesma que o
// pipeline de ingestão grava (ingestao/extracao/datas.py): ano 0 = 1 a.C.,
// ano -1 = 2 a.C., ano -N = N+1 a.C. Ex.: "-2559-01-01" = 2560 a.C.
// `Date` do JS lida mal com anos estendidos/negativos de forma consistente entre
// engines, então extraímos o ano diretamente da string ISO em vez de parsear com Date.
export function getYear(dateStr: string): number {
  const match = dateStr.match(/^(-?\d+)/);
  return match ? parseInt(match[1], 10) : 0;
}

export function formatYear(year: number): string {
  if (year <= 0) return `${1 - year} a.C.`;
  return `${year} d.C.`;
}
