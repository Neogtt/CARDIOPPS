"""Laboratuvar metninden kaba sayı önerileri — hata yapabilir; kullanıcı doğrulamalıdır."""

from __future__ import annotations

import re
from typing import TypedDict


class LabHints(TypedDict, total=False):
    ldl: float
    hs_crp: float
    lpa: float


def _first_float(patterns: list[str], text: str) -> float | None:
    t = text.replace(",", ".")
    for pat in patterns:
        m = re.search(pat, t, re.IGNORECASE | re.MULTILINE)
        if m:
            try:
                return float(m.group(1).replace(",", "."))
            except ValueError:
                continue
    return None


def suggest_lab_values_from_text(text: str) -> LabHints:
    if not text or not text.strip():
        return {}

    hints: LabHints = {}

    ldl = _first_float(
        [
            r"(?i)LDL[-\s]?C(?:olesterol)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*(?:mg/?d?l)?",
            r"(?i)LDL\s*[:=]\s*(\d+(?:[.,]\d+)?)",
            r"(?i)low[-\s]?density[^0-9]{0,40}(\d+(?:[.,]\d+)?)",
        ],
        text,
    )
    if ldl is not None and 20 <= ldl <= 500:
        hints["ldl"] = ldl

    crp = _first_float(
        [
            r"(?i)hs[-\s]?CRP\s*[:=]?\s*(\d+(?:[.,]\d+)?)",
            r"(?i)high[-\s]?sensitivity\s+CRP\s*[:=]?\s*(\d+(?:[.,]\d+)?)",
            r"(?i)CRP\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*(?:mg/L)?",
        ],
        text,
    )
    if crp is not None and 0 <= crp <= 200:
        hints["hs_crp"] = crp

    lpa = _first_float(
        [
            r"(?i)Lp\s*\(?\s*a\s*\)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)",
            r"(?i)lipoprotein\s*\(?\s*a\s*\)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)",
            r"(?i)L\s*p\s*\(\s*a\s*\)\s*[:=]?\s*(\d+(?:[.,]\d+)?)",
        ],
        text,
    )
    if lpa is not None and 1 <= lpa <= 500:
        hints["lpa"] = lpa

    return hints
