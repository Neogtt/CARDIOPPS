# CARDIO — CAD biyobelirteç özeti

Bu depoda iki parça vardır:

1. **`web/`** — Next.js arayüzü; **Vercel** üzerinde barındırmak için uygundur (kök dizin olarak `web` seçin).
2. **Kök** — `streamlit_app.py` ve `cad_risk/`; **Streamlit** yerel veya Streamlit Community Cloud / Render gibi sürekli çalışan bir Python ortamında çalıştırılır.

Streamlit, sürekli açık bir Python süreci gerektirdiği için Vercel’in sunucusuz modeliyle doğrudan uyumlu değildir. Aynı eşikler ve sınıflandırma `cad_risk/engine.py` ile `web/src/lib/risk.ts` içinde paralel tutulmuştur; eşik değiştirirken ikisini birlikte güncelleyin.

## Yerel — Streamlit

```bash
cd CARDIO
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Yerel — Next.js (Vercel ile aynı build)

```bash
cd web
npm install
npm run dev
```

## Vercel deploy

1. Bu repoyu GitHub’a gönderin.
2. [Vercel](https://vercel.com) → New Project → repoyu içe aktarın.
3. **Root Directory** olarak `web` klasörünü seçin.
4. Varsayılan Next.js ayarlarıyla deploy edin.

Tıbbi uyarı: Araç tanı koymaz; yalnızca bilgilendirme ve ön tarama çerçevesindedir.
