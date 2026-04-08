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

st.set_page_config(
    page_title="CAD Biyobelirteç Özeti",
    page_icon="🫀",
    layout="centered",
)

DISCLAIMER = (
    "Bu araç tanı koymaz, tedavi önermez ve yalnızca bilgilendirme / ön tarama amaçlıdır. "
    "Sonuçları mutlaka bir hekimle değerlendirin."
)


def main() -> None:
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
            value=50,
            help="Genetik risk skorunuz persentil olarak girilmelidir.",
        )
        hs_crp = st.number_input("hs-CRP (mg/L)", min_value=0.0, value=1.0, format="%.2f")
        ldl = st.number_input("LDL-Kolesterol (mg/dL)", min_value=0.0, value=100.0, format="%.1f")
        lpa = st.number_input("Lp(a) (mg/dL)", min_value=0.0, value=30.0, format="%.1f")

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
