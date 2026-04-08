"""Koroner risk biyobelirteç değerlendirmesi — ön tarama / eğitim amaçlı; tanı koymaz."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

THRESHOLDS = {
    "cad_prs_percentile": 80,
    "hs_crp_mg_l": 2.0,
    "ldl_mg_dl": 130.0,
    "lpa_mg_dl": 50.0,
}

RiskTier = Literal["low", "moderate", "high"]


@dataclass(frozen=True)
class MarkerResult:
    key: str
    label_tr: str
    value: float
    unit: str
    threshold: float
    high: bool


def evaluate_markers(
    cad_prs_percentile: float,
    hs_crp_mg_l: float,
    ldl_mg_dl: float,
    lpa_mg_dl: float,
) -> tuple[list[MarkerResult], int]:
    markers = [
        MarkerResult(
            key="cad_prs",
            label_tr="CAD PRS (genetik risk, persentil)",
            value=cad_prs_percentile,
            unit="persentil",
            threshold=THRESHOLDS["cad_prs_percentile"],
            high=cad_prs_percentile >= THRESHOLDS["cad_prs_percentile"],
        ),
        MarkerResult(
            key="hs_crp",
            label_tr="hs-CRP",
            value=hs_crp_mg_l,
            unit="mg/L",
            threshold=THRESHOLDS["hs_crp_mg_l"],
            high=hs_crp_mg_l >= THRESHOLDS["hs_crp_mg_l"],
        ),
        MarkerResult(
            key="ldl",
            label_tr="LDL-Kolesterol",
            value=ldl_mg_dl,
            unit="mg/dL",
            threshold=THRESHOLDS["ldl_mg_dl"],
            high=ldl_mg_dl >= THRESHOLDS["ldl_mg_dl"],
        ),
        MarkerResult(
            key="lpa",
            label_tr="Lp(a)",
            value=lpa_mg_dl,
            unit="mg/dL",
            threshold=THRESHOLDS["lpa_mg_dl"],
            high=lpa_mg_dl >= THRESHOLDS["lpa_mg_dl"],
        ),
    ]
    n_high = sum(1 for m in markers if m.high)
    return markers, n_high


def risk_tier(n_high: int) -> RiskTier:
    if n_high == 0:
        return "low"
    if n_high <= 2:
        return "moderate"
    return "high"


def age_bucket_relative_risk_note(age: int | None) -> str | None:
    """UK Biobank çalışmasından yaş gruplarına göre göreli risk (4 belirteç yüksek senaryosu)."""
    if age is None:
        return None
    if 40 <= age <= 49:
        return (
            "Çalışmada dört gösterge de yüksek olanlarda, 40–49 yaş grubunda göreli risk "
            "yaklaşık 13.8 kat olarak bildirilmiştir (referans: popülasyon çalışması)."
        )
    if 50 <= age <= 59:
        return (
            "Aynı senaryoda 50–59 yaş için bildirilen göreli risk yaklaşık 4.2 kattır."
        )
    if 60 <= age <= 69:
        return (
            "60–69 yaş için bildirilen göreli risk yaklaşık 2.6 kattır."
        )
    return "Yaşınız bu çalışmanın örnekleme aralığının (40–69) dışında; yaş-spesifik çarpanlar doğrudan uygulanmayabilir."
