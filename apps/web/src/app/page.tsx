export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 px-6 py-10 text-cyan-50">
      <section className="mx-auto max-w-5xl rounded-2xl border border-cyan-400/20 bg-slate-900/70 p-8 shadow-2xl shadow-cyan-950/30">
        <div className="mb-8 flex items-center justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.28em] text-cyan-400">
              OMNEX Foundation
            </p>
            <h1 className="mt-2 text-3xl font-bold">
              Options Intelligence Terminal
            </h1>
          </div>
          <span className="rounded-full border border-amber-400/40 bg-amber-400/10 px-3 py-1 text-xs font-bold text-amber-300">
            MOCK DATA
          </span>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          <article className="rounded-xl border border-slate-700 bg-slate-950 p-5">
            <p className="text-sm text-slate-400">Platform</p>
            <p className="mt-2 font-semibold text-cyan-300">Modular Monolith</p>
          </article>
          <article className="rounded-xl border border-slate-700 bg-slate-950 p-5">
            <p className="text-sm text-slate-400">Market Data</p>
            <p className="mt-2 font-semibold text-amber-300">Mock / Not Live</p>
          </article>
          <article className="rounded-xl border border-slate-700 bg-slate-950 p-5">
            <p className="text-sm text-slate-400">Trading</p>
            <p className="mt-2 font-semibold text-slate-200">
              No Real-Money Orders
            </p>
          </article>
        </div>
      </section>
    </main>
  );
}
