"""
CAD biyobelirteç ön tarama arayüzü (Streamlit).
Yerel: streamlit run streamlit_app.py
"""

from __future__ import annotations

import streamlit as st

from cad_risk.engine import (
    THRESHOLDS,
    age_bucket_relative_risk_note,
    evaluate_markers,
    risk_tier,
)
from cad_risk.lab_hints import suggest_lab_values_from_text
from cad_risk.pdf_extract import pdf_bytes_to_text

st.set_page_config(
    page_title="CAD Biyobelirteç Özeti",
    page_icon="🫀",
    layout="centered",
)

DISCLAIMER = (
    "Bu araç tanı koymaz, tedavi önermez ve yalnızca bilgilendirme / ön tarama amaçlıdır. "
    "Sonuçları mutlaka bir hekimle değerlendirin."
)


def _init_lab_defaults() -> None:
    defaults = {"cad_prs": 50, "hs_crp": 1.0, "ldl": 100.0, "lpa": 30.0}
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _process_pdf_upload(uploaded: object) -> None:
    if uploaded is None:
        for k in ("pdf_file_id", "pdf_extracted_text", "pdf_hints", "pdf_error", "pdf_warn"):
            st.session_state.pop(k, None)
        return
    name = getattr(uploaded, "name", "file")
    size = getattr(uploaded, "size", 0)
    file_id = f"{name}_{size}"
    if st.session_state.get("pdf_file_id") == file_id and "pdf_extracted_text" in st.session_state:
        return
    try:
        data = uploaded.getvalue() if hasattr(uploaded, "getvalue") else uploaded.read()
        if len(data) > 8 * 1024 * 1024:
            st.session_state["pdf_error"] = "Dosya 8 MB'dan küçük olmalıdır."
            return
        text = pdf_bytes_to_text(data)
        st.session_state["pdf_file_id"] = file_id
        st.session_state["pdf_extracted_text"] = text
        st.session_state["pdf_hints"] = suggest_lab_values_from_text(text)
        st.session_state["pdf_error"] = None
        if not text.strip():
            st.session_state["pdf_warn"] = (
                "Metin çıkarılamadı. Dosya taranmış görüntü olabilir; değerleri elle girin."
            )
        else:
            st.session_state["pdf_warn"] = None
    except Exception as e:  # noqa: BLE001 — kullanıcıya mesaj
        st.session_state["pdf_error"] = str(e)
        st.session_state["pdf_extracted_text"] = ""
        st.session_state["pdf_hints"] = {}


def main() -> None:
    _init_lab_defaults()

    st.title("Koroner arter hastalığı — biyobelirteç özeti")
    st.caption("Dört gösterge: CAD PRS · hs-CRP · LDL-C · Lp(a)")
    st.info(DISCLAIMER)

    tab1, tab2, tab3 = st.tabs(["1. Hasta bilgileri", "2. Laboratuvar", "3. Sonuç"])

    with tab1:
        st.subheader("İsteğe bağlı klinik bağlam")
        c1, c2 = st.columns(2)
        with c1:
            age = st.number_input(
                "Yaş",
                min_value=18,
                max_value=100,
                value=45,
                help="Yaş grubu bilgilendirmesi için kullanılır.",
            )
        with c2:
            sex = st.radio(
                "Cinsiyet",
                ["Belirtmek istemiyorum", "Kadın", "Erkek"],
                horizontal=True,
            )
        st.session_state["age"] = age
        st.session_state["sex"] = sex

    with tab2:
        st.subheader("PDF’ten okuma (isteğe bağlı)")
        st.caption(
            "Dijital (metin tabanlı) PDF’lerde çalışır. Taranmış raporlarda metin çıkmaz; "
            "otomatik sayı yakalama hatalı olabilir — değerleri mutlaka kontrol edin."
        )
        uploaded = st.file_uploader("Laboratuvar PDF yükle", type="pdf", accept_multiple_files=False)
        _process_pdf_upload(uploaded)

        if st.session_state.get("pdf_error"):
            st.error(f"PDF hatası: {st.session_state['pdf_error']}")

        if st.session_state.get("pdf_warn"):
            st.warning(st.session_state["pdf_warn"])

        hints = st.session_state.get("pdf_hints") or {}
        if hints:
            st.success(
                "Önerilen değerler (metinden): "
                + ", ".join(
                    f"{k}={v}"
                    for k, v in [
                        ("LDL", hints.get("ldl")),
                        ("hs-CRP", hints.get("hs_crp")),
                        ("Lp(a)", hints.get("lpa")),
                    ]
                    if v is not None
                )
            )
            if st.button("Bu önerileri forma uygula", type="primary"):
                if hints.get("ldl") is not None:
                    st.session_state["ldl"] = float(hints["ldl"])
                if hints.get("hs_crp") is not None:
                    st.session_state["hs_crp"] = float(hints["hs_crp"])
                if hints.get("lpa") is not None:
                    st.session_state["lpa"] = float(hints["lpa"])
                st.rerun()

        ext = st.session_state.get("pdf_extracted_text") or ""
        if ext:
            with st.expander("Çıkarılan metin önizlemesi", expanded=False):
                st.text_area("PDF metni", value=ext[:12000], height=220, disabled=True, label_visibility="collapsed")
                if len(ext) > 12000:
                    st.caption(f"… Toplam {len(ext)} karakter; ilk 12000 gösteriliyor.")

        st.divider()
        st.subheader("Laboratuvar değerleri")
        st.caption(
            f"Eşikler: PRS ≥ {THRESHOLDS['cad_prs_percentile']} persentil · "
            f"hs-CRP ≥ {THRESHOLDS['hs_crp_mg_l']} mg/L · "
            f"LDL-C ≥ {THRESHOLDS['ldl_mg_dl']} mg/dL · "
            f"Lp(a) ≥ {THRESHOLDS['lpa_mg_dl']} mg/dL"
        )
        cad_prs = st.slider(
            "CAD PRS (persentil)",
            min_value=1,
            max_value=99,
            key="cad_prs",
            help="Genetik risk skorunuz persentil olarak girilmelidir. PDF’de genelde bulunmaz.",
        )
        hs_crp = st.number_input("hs-CRP (mg/L)", min_value=0.0, format="%.2f", key="hs_crp")
        ldl = st.number_input("LDL-Kolesterol (mg/dL)", min_value=0.0, format="%.1f", key="ldl")
        lpa = st.number_input("Lp(a) (mg/dL)", min_value=0.0, format="%.1f", key="lpa")

        markers, n_high = evaluate_markers(
            float(cad_prs),
            float(hs_crp),
            float(ldl),
            float(lpa),
        )
        tier = risk_tier(n_high)

        st.session_state["markers"] = markers
        st.session_state["n_high"] = n_high
        st.session_state["tier"] = tier

    with tab3:
        st.subheader("Özet")
        if "markers" not in st.session_state:
            st.warning("Önce «Laboratuvar» sekmesinden değer girin.")
            return

        markers = st.session_state["markers"]
        n_high = st.session_state["n_high"]
        tier = st.session_state["tier"]
        age = st.session_state.get("age")
        sex = st.session_state.get("sex")

        tier_tr = {"low": "Düşük", "moderate": "Orta", "high": "Yüksek"}
        st.metric("Yüksek sayısı", f"{n_high} / 4")
        st.metric("Özet kategori", tier_tr[tier])

        if sex == "Kadın" and n_high == 4:
            st.caption(
                "Çalışmada dört gösterge birden yüksek olan kadınlarda göreli risk yaklaşık 5.62 kat bildirilmiştir."
            )
        elif sex == "Erkek" and n_high == 4:
            st.caption(
                "Çalışmada dört gösterge birden yüksek olan erkeklerde göreli risk yaklaşık 4.5 kat bildirilmiştir."
            )

        note = age_bucket_relative_risk_note(int(age) if age is not None else None)
        if note:
            st.caption(note)

        st.divider()
        for m in markers:
            durum = "Yüksek" if m.high else "Hedef aralıkta"
            st.write(f"**{m.label_tr}**: {m.value} {m.unit} → {durum} (eşik ≥ {m.threshold})")

        st.divider()
        st.markdown(
            """
**Kısa yorum**
- Tek bir kolesterol ölçümü yerine bu dört göstergenin birlikte değerlendirilmesi risk tahminini güçlendirebilir.
- Yüksek çıkan parametreler için hekiminiz LDL hedefleri, inflamasyon ve Lp(a) yönetimini tartışır.
            """
        )
        st.warning(DISCLAIMER)


if __name__ == "__main__":
    main()
