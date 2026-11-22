"use client";

import { useEffect, useState } from "react";

type HealthResponse = {
  backend?: string;
  database?: string;
};

export function ConnectionCards() {
  const [health, setHealth] = useState<HealthResponse | null>(null);

  useEffect(() => {
    let active = true;
    const checkHealth = async () => {
      try {
        const response = await fetch("/api/health", { cache: "no-store" });
        const value = (await response.json()) as HealthResponse;
        if (active) setHealth(response.ok ? value : null);
      } catch {
        if (active) setHealth(null);
      }
    };

    void checkHealth();
    const interval = window.setInterval(() => void checkHealth(), 15_000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  const backendConnected = health?.backend === "CONNECTED";
  const databaseConnected = health?.database === "CONNECTED";
  const unresolved = health === null;

  return (
    <div className="grid gap-4 sm:grid-cols-2" aria-live="polite">
      <article className="rounded-xl border border-slate-700 bg-slate-950 p-5">
        <p className="text-sm text-slate-400">Backend</p>
        <p className={`mt-2 font-semibold ${backendConnected ? "text-emerald-300" : "text-amber-300"}`}>
          Backend {unresolved ? "Checking" : backendConnected ? "Connected" : "Disconnected"}
        </p>
      </article>
      <article className="rounded-xl border border-slate-700 bg-slate-950 p-5">
        <p className="text-sm text-slate-400">PostgreSQL</p>
        <p className={`mt-2 font-semibold ${databaseConnected ? "text-emerald-300" : "text-amber-300"}`}>
          Database {unresolved ? "Checking" : databaseConnected ? "Connected" : "Disconnected"}
        </p>
      </article>
      <article className="rounded-xl border border-slate-700 bg-slate-950 p-5 sm:col-span-2">
        <p className="text-sm text-slate-400">Live Market Provider</p>
        <p className="mt-2 font-semibold text-amber-300">Market Data Not Configured</p>
        <p className="mt-2 text-sm text-slate-400">
          Development market responses, where available, are simulated and labelled MOCK.
        </p>
      </article>
    </div>
  );
}
