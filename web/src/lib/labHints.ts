/**
 * cad_risk/lab_hints.py ile aynı desenler — güncellerken ikisini birlikte değiştirin.
 */

export type LabHints = {
  ldl?: number;
  hsCrp?: number;
  lpa?: number;
};

function firstFloat(patterns: RegExp[], text: string): number | undefined {
  const t = text.replace(/,/g, ".");
  for (const pat of patterns) {
    const m = t.match(pat);
    if (m?.[1]) {
      const v = parseFloat(m[1].replace(",", "."));
      if (!Number.isNaN(v)) return v;
    }
  }
  return undefined;
}

export function suggestLabValuesFromText(text: string): LabHints {
  if (!text.trim()) return {};

  const hints: LabHints = {};

  const ldl = firstFloat(
    [
      /LDL[-\s]?C(?:olesterol)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*(?:mg\/?d?l)?/i,
      /LDL\s*[:=]\s*(\d+(?:[.,]\d+)?)/i,
      /low[-\s]?density[^0-9]{0,40}(\d+(?:[.,]\d+)?)/i,
    ],
    text,
  );
  if (ldl !== undefined && ldl >= 20 && ldl <= 500) hints.ldl = ldl;

  const crp = firstFloat(
    [
      /hs[-\s]?CRP\s*[:=]?\s*(\d+(?:[.,]\d+)?)/i,
      /high[-\s]?sensitivity\s+CRP\s*[:=]?\s*(\d+(?:[.,]\d+)?)/i,
      /CRP\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*(?:mg\/L)?/i,
    ],
    text,
  );
  if (crp !== undefined && crp >= 0 && crp <= 200) hints.hsCrp = crp;

  const lpa = firstFloat(
    [
      /Lp\s*\(?\s*a\s*\)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)/i,
      /lipoprotein\s*\(?\s*a\s*\)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)/i,
      /L\s*p\s*\(\s*a\s*\)\s*[:=]?\s*(\d+(?:[.,]\d+)?)/i,
    ],
    text,
  );
  if (lpa !== undefined && lpa >= 1 && lpa <= 500) hints.lpa = lpa;

  return hints;
}
