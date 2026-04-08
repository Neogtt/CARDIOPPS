import { NextRequest, NextResponse } from "next/server";
import { PDFParse } from "pdf-parse";
import { suggestLabValuesFromText } from "@/lib/labHints";

export const runtime = "nodejs";

const MAX_BYTES = 8 * 1024 * 1024;

export async function POST(req: NextRequest) {
  try {
    const ct = req.headers.get("content-type") || "";
    if (!ct.includes("multipart/form-data")) {
      return NextResponse.json({ error: "multipart/form-data bekleniyor." }, { status: 400 });
    }

    const form = await req.formData();
    const file = form.get("file");
    if (!file || !(file instanceof Blob)) {
      return NextResponse.json({ error: "PDF dosyası gerekli." }, { status: 400 });
    }
    if (file.size > MAX_BYTES) {
      return NextResponse.json(
        { error: `Dosya çok büyük (en fazla ${MAX_BYTES / 1024 / 1024} MB).` },
        { status: 413 },
      );
    }

    const buf = Buffer.from(await file.arrayBuffer());
    const parser = new PDFParse({ data: buf });
    let text = "";
    try {
      const parsed = await parser.getText();
      text = (parsed.text || "").trim();
    } finally {
      await parser.destroy();
    }

    if (!text) {
      return NextResponse.json({
        text: "",
        hints: {},
        warning:
          "Metin çıkarılamadı. Dosya taranmış görüntü olabilir; değerleri elle girin veya metin tabanlı PDF kullanın.",
      });
    }

    const hints = suggestLabValuesFromText(text);

    return NextResponse.json({
      text,
      hints,
      warning: null as string | null,
    });
  } catch (e) {
    const msg = e instanceof Error ? e.message : "Bilinmeyen hata";
    return NextResponse.json(
      { error: `PDF okunamadı: ${msg}` },
      { status: 422 },
    );
  }
}
