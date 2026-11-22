import { ConnectionCards } from "./connection-cards";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 px-6 py-10 text-cyan-50">
      <section className="mx-auto max-w-5xl rounded-2xl border border-cyan-400/20 bg-slate-900/70 p-8 shadow-2xl shadow-cyan-950/30">
        <div className="mb-8 flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.28em] text-cyan-400">
              OMNEX · Smarter Signals. Better Decisions.
            </p>
            <h1 className="mt-2 text-3xl font-bold">Welcome to OMNEX</h1>
          </div>
          <span className="rounded-full border border-amber-400/40 bg-amber-400/10 px-3 py-1 text-xs font-bold text-amber-300">
            MOCK DATA
          </span>
        </div>

        <ConnectionCards />
      </section>
    </main>
  );
}
