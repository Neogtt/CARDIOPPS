/**
 * cad_risk/engine.py ile aynı eşikler ve sınıflandırma — senkron tutulmalı.
 */

export const THRESHOLDS = {
  cadPrsPercentile: 80,
  hsCrpMgL: 2,
  ldlMgDl: 130,
  lpaMgDl: 50,
} as const;

export type RiskTier = "low" | "moderate" | "high";

export type MarkerResult = {
  key: string;
  labelTr: string;
  value: number;
  unit: string;
  threshold: number;
  high: boolean;
};

export function evaluateMarkers(
  cadPrsPercentile: number,
  hsCrpMgL: number,
  ldlMgDl: number,
  lpaMgDl: number,
): { markers: MarkerResult[]; nHigh: number } {
  const markers: MarkerResult[] = [
    {
      key: "cad_prs",
      labelTr: "CAD PRS (genetik risk, persentil)",
      value: cadPrsPercentile,
      unit: "persentil",
      threshold: THRESHOLDS.cadPrsPercentile,
      high: cadPrsPercentile >= THRESHOLDS.cadPrsPercentile,
    },
    {
      key: "hs_crp",
      labelTr: "hs-CRP",
      value: hsCrpMgL,
      unit: "mg/L",
      threshold: THRESHOLDS.hsCrpMgL,
      high: hsCrpMgL >= THRESHOLDS.hsCrpMgL,
    },
    {
      key: "ldl",
      labelTr: "LDL-Kolesterol",
      value: ldlMgDl,
      unit: "mg/dL",
      threshold: THRESHOLDS.ldlMgDl,
      high: ldlMgDl >= THRESHOLDS.ldlMgDl,
    },
    {
      key: "lpa",
      labelTr: "Lp(a)",
      value: lpaMgDl,
      unit: "mg/dL",
      threshold: THRESHOLDS.lpaMgDl,
      high: lpaMgDl >= THRESHOLDS.lpaMgDl,
    },
  ];
  const nHigh = markers.filter((m) => m.high).length;
  return { markers, nHigh };
}

export function riskTier(nHigh: number): RiskTier {
  if (nHigh === 0) return "low";
  if (nHigh <= 2) return "moderate";
  return "high";
}

export function ageBucketRelativeRiskNote(age: number | null): string | null {
  if (age === null) return null;
  if (age >= 40 && age <= 49) {
    return (
      "Çalışmada dört gösterge de yüksek olanlarda, 40–49 yaş grubunda göreli risk " +
      "yaklaşık 13.8 kat olarak bildirilmiştir (referans: popülasyon çalışması)."
    );
  }
  if (age >= 50 && age <= 59) {
    return "Aynı senaryoda 50–59 yaş için bildirilen göreli risk yaklaşık 4.2 kattır.";
  }
  if (age >= 60 && age <= 69) {
    return "60–69 yaş için bildirilen göreli risk yaklaşık 2.6 kattır.";
  }
  return (
    "Yaşınız bu çalışmanın örnekleme aralığının (40–69) dışında; yaş-spesifik çarpanlar doğrudan uygulanmayabilir."
  );
}

export const tierLabelTr: Record<RiskTier, string> = {
  low: "Düşük",
  moderate: "Orta",
  high: "Yüksek",
};
