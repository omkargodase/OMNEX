import { NextResponse } from "next/server";

export async function GET() {
  const apiBaseUrl = (process.env.OMNEX_API_URL ?? "http://localhost:8000").replace(
    /\/$/,
    "",
  );

  try {
    const response = await fetch(`${apiBaseUrl}/health`, { cache: "no-store" });
    if (!response.ok) {
      return NextResponse.json({ backend: "DISCONNECTED", database: "DISCONNECTED" }, { status: 503 });
    }

    const health = (await response.json()) as {
      backend?: string;
      database?: string;
      market_data_provider?: string;
    };
    return NextResponse.json(health, { headers: { "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({ backend: "DISCONNECTED", database: "DISCONNECTED" }, { status: 503 });
  }
}
