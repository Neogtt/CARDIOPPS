"""Dijital PDF'lerden düz metin çıkarımı (taralı tarama PDF'leri desteklenmez)."""

from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader


def pdf_bytes_to_text(data: bytes) -> str:
    reader = PdfReader(BytesIO(data))
    parts: list[str] = []
    for page in reader.pages:
        t = page.extract_text()
        if t:
            parts.append(t)
    return "\n".join(parts).strip()
