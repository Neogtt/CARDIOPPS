"use client";

import { useMemo, useState } from "react";
import {
  THRESHOLDS,
  ageBucketRelativeRiskNote,
  evaluateMarkers,
  riskTier,
  tierLabelTr,
  type RiskTier,
} from "@/lib/risk";

const DISCLAIMER =
  "Bu araç tanı koymaz, tedavi önermez ve yalnızca bilgilendirme / ön tarama amaçlıdır. Sonuçları mutlaka bir hekimle değerlendirin.";

type Sex = "unspecified" | "female" | "male";

function tierBadgeClass(tier: RiskTier): string {
  switch (tier) {
    case "low":
      return "bg-emerald-100 text-emerald-900 ring-emerald-200";
    case "moderate":
      return "bg-amber-100 text-amber-900 ring-amber-200";
    case "high":
      return "bg-rose-100 text-rose-900 ring-rose-200";
    default:
      return "bg-zinc-100 text-zinc-900 ring-zinc-200";
  }
}

export default function Home() {
  const [age, setAge] = useState(45);
  const [sex, setSex] = useState<Sex>("unspecified");
  const [cadPrs, setCadPrs] = useState(50);
  const [hsCrp, setHsCrp] = useState(1);
  const [ldl, setLdl] = useState(100);
  const [lpa, setLpa] = useState(30);

  const { markers, nHigh } = useMemo(
    () => evaluateMarkers(cadPrs, hsCrp, ldl, lpa),
    [cadPrs, hsCrp, ldl, lpa],
  );
  const tier = riskTier(nHigh);
  const ageNote = ageBucketRelativeRiskNote(age);

  return (
    <div className="min-h-full flex-1 bg-zinc-50 text-zinc-900">
      <main className="mx-auto flex max-w-2xl flex-col gap-8 px-4 py-10 sm:py-14">
        <header className="space-y-2">
          <p className="text-sm font-medium text-rose-700">Ön tarama — karar destek</p>
          <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">
            Koroner risk — dört biyobelirteç özeti
          </h1>
          <p className="text-sm text-zinc-600">
            CAD PRS · hs-CRP · LDL-C · Lp(a) — eşikler araştırma özetine göre
            basitleştirilmiştir.
          </p>
        </header>

        <section
          className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950"
          role="note"
        >
          {DISCLAIMER}
        </section>

        <section className="rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm">
          <h2 className="text-lg font-semibold">Hasta bilgileri</h2>
          <p className="mt-1 text-sm text-zinc-600">İsteğe bağlı — yaş grubu notu için.</p>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <label className="flex flex-col gap-1 text-sm">
              <span className="font-medium text-zinc-800">Yaş</span>
              <input
                type="number"
                min={18}
                max={100}
                value={age}
                onChange={(e) => setAge(Number(e.target.value))}
                className="rounded-lg border border-zinc-300 px-3 py-2 text-base outline-none ring-zinc-400 focus:ring-2"
              />
            </label>
            <fieldset className="flex flex-col gap-2 text-sm">
              <legend className="font-medium text-zinc-800">Cinsiyet</legend>
              <div className="flex flex-wrap gap-3">
                {(
                  [
                    ["unspecified", "Belirtmek istemiyorum"],
                    ["female", "Kadın"],
                    ["male", "Erkek"],
                  ] as const
                ).map(([value, label]) => (
                  <label
                    key={value}
                    className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-zinc-200 px-3 py-2 has-[:checked]:border-zinc-800 has-[:checked]:bg-zinc-50"
                  >
                    <input
                      type="radio"
                      name="sex"
                      value={value}
                      checked={sex === value}
                      onChange={() => setSex(value)}
                      className="accent-zinc-900"
                    />
                    {label}
                  </label>
                ))}
              </div>
            </fieldset>
          </div>
        </section>

        <section className="rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm">
          <h2 className="text-lg font-semibold">Laboratuvar</h2>
          <p className="mt-1 text-sm text-zinc-600">
            Eşikler: PRS ≥ {THRESHOLDS.cadPrsPercentile} persentil · hs-CRP ≥{" "}
            {THRESHOLDS.hsCrpMgL} mg/L · LDL-C ≥ {THRESHOLDS.ldlMgDl} mg/dL · Lp(a) ≥{" "}
            {THRESHOLDS.lpaMgDl} mg/dL
          </p>
          <div className="mt-4 grid gap-4">
            <label className="flex flex-col gap-2 text-sm">
              <span className="font-medium">CAD PRS (persentil)</span>
              <input
                type="range"
                min={1}
                max={99}
                value={cadPrs}
                onChange={(e) => setCadPrs(Number(e.target.value))}
                className="w-full accent-zinc-900"
              />
              <span className="text-zinc-600">{cadPrs}</span>
            </label>
            <label className="flex flex-col gap-1 text-sm">
              <span className="font-medium">hs-CRP (mg/L)</span>
              <input
                type="number"
                min={0}
                step="0.01"
                value={hsCrp}
                onChange={(e) => setHsCrp(Number(e.target.value))}
                className="rounded-lg border border-zinc-300 px-3 py-2 text-base outline-none focus:ring-2 focus:ring-zinc-400"
              />
            </label>
            <label className="flex flex-col gap-1 text-sm">
              <span className="font-medium">LDL-Kolesterol (mg/dL)</span>
              <input
                type="number"
                min={0}
                step="0.1"
                value={ldl}
                onChange={(e) => setLdl(Number(e.target.value))}
                className="rounded-lg border border-zinc-300 px-3 py-2 text-base outline-none focus:ring-2 focus:ring-zinc-400"
              />
            </label>
            <label className="flex flex-col gap-1 text-sm">
              <span className="font-medium">Lp(a) (mg/dL)</span>
              <input
                type="number"
                min={0}
                step="0.1"
                value={lpa}
                onChange={(e) => setLpa(Number(e.target.value))}
                className="rounded-lg border border-zinc-300 px-3 py-2 text-base outline-none focus:ring-2 focus:ring-zinc-400"
              />
            </label>
          </div>
        </section>

        <section className="rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm">
          <h2 className="text-lg font-semibold">Sonuç</h2>
          <div className="mt-4 flex flex-wrap items-center gap-4">
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-zinc-500">
                Yüksek sayısı
              </p>
              <p className="text-2xl font-semibold tabular-nums">
                {nHigh} <span className="text-lg font-normal text-zinc-500">/ 4</span>
              </p>
            </div>
            <span
              className={`inline-flex items-center rounded-full px-4 py-1.5 text-sm font-semibold ring-1 ring-inset ${tierBadgeClass(tier)}`}
            >
              Özet: {tierLabelTr[tier]} risk
            </span>
          </div>

          {sex === "female" && nHigh === 4 && (
            <p className="mt-4 text-sm text-zinc-600">
              Çalışmada dört gösterge birden yüksek olan kadınlarda göreli risk yaklaşık{" "}
              <strong>5.62</strong> kat bildirilmiştir.
            </p>
          )}
          {sex === "male" && nHigh === 4 && (
            <p className="mt-4 text-sm text-zinc-600">
              Çalışmada dört gösterge birden yüksek olan erkeklerde göreli risk yaklaşık{" "}
              <strong>4.5</strong> kat bildirilmiştir.
            </p>
          )}
          {ageNote && <p className="mt-3 text-sm text-zinc-600">{ageNote}</p>}

          <ul className="mt-6 space-y-3 border-t border-zinc-100 pt-4 text-sm">
            {markers.map((m) => (
              <li
                key={m.key}
                className="flex flex-col gap-0.5 rounded-lg bg-zinc-50 px-3 py-2 sm:flex-row sm:items-baseline sm:justify-between"
              >
                <span className="font-medium text-zinc-800">{m.labelTr}</span>
                <span className="text-zinc-600">
                  {m.value} {m.unit}
                  {m.high ? (
                    <span className="ml-2 font-medium text-rose-700">Yüksek</span>
                  ) : (
                    <span className="ml-2 text-emerald-700">Hedef aralığında</span>
                  )}
                  <span className="ml-1 text-zinc-400">(eşik ≥ {m.threshold})</span>
                </span>
              </li>
            ))}
          </ul>

          <div className="mt-6 rounded-lg bg-zinc-50 p-4 text-sm text-zinc-700">
            <p className="font-medium text-zinc-900">Kısa yorum</p>
            <ul className="mt-2 list-inside list-disc space-y-1">
              <li>Tek bir kolesterol ölçümü yerine bu dört göstergenin birlikte değerlendirilmesi risk tahminini güçlendirebilir.</li>
              <li>Yüksek çıkan parametreler için hekiminiz LDL hedefleri, inflamasyon ve Lp(a) yönetimini tartışır.</li>
            </ul>
          </div>

          <p className="mt-4 text-xs text-zinc-500">{DISCLAIMER}</p>
        </section>
      </main>
    </div>
  );
}
