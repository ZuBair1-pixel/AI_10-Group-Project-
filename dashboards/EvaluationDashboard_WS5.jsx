import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Cell, ResponsiveContainer, PieChart, Pie, Legend } from "recharts";

// ---- Real data, derived from files actually on disk in this project ----
// Source: results/tables/retrieval_eval_summary.csv (built by
// evaluation/build_dashboard_tables.py from results/logs/retrieval_evaluation_all_k.txt)
const RETRIEVAL = [
  { k: "k=1", hitRate: 0.95, latencyMs: 0.915 },
  { k: "k=2", hitRate: 0.95, latencyMs: 0.897 },
  { k: "k=3", hitRate: 0.95, latencyMs: 0.923 },
];

// Real similarity scores from the same log (min/max of the 19 genuine hits,
// vs the 1 deliberate out-of-scope query)
const OOS_GAP = [
  { label: "Out-of-scope query\n(the 1 miss)", value: 0.2674, tag: "real" },
  { label: "In-scope hits\n(lowest)", value: 0.2651, tag: "real" },
  { label: "In-scope hits\n(highest)", value: 0.674, tag: "real" },
];

// Source: data/processed/finetuning/manifest.json (WS3, real run)
const DATASET_SPLIT = [
  { name: "train", value: 35 },
  { name: "val", value: 7 },
  { name: "test", value: 8 },
];

// Source: documentation/workstreams/Workstream2_Model_Selection_Benchmarking.docx
// (verified/sourced specs — NOT measured experimental results)
const MODELS = [
  { model: "Qwen3-8B", params: "8.2B", ctx: "131K", license: "Apache 2.0", vram: "5-6 GB", commercial: "Unrestricted", role: "Primary" },
  { model: "Gemma 3 4B", params: "4B", ctx: "128K", license: "Gemma (custom)", vram: "2.2 GB", commercial: "Permitted, review terms", role: "Primary" },
  { model: "Phi-4-mini", params: "3.8B", ctx: "128K", license: "MIT", vram: "<4 GB", commercial: "Unrestricted", role: "Primary" },
  { model: "Mistral Small 3.1", params: "24B", ctx: "128K", license: "Apache 2.0", vram: "14-16 GB", commercial: "Unrestricted", role: "Comparison-only" },
];

const MATRIX = [
  { useCase: "1. Low-resource computers", model: "Gemma 3 4B", why: "Lowest VRAM footprint (~2.2GB Q4) of the three primary models.", real: ["Hardware", "License"], pending: ["Accuracy", "Speed", "Hallucination"] },
  { useCase: "2. Local deployment", model: "Qwen3-8B / Gemma 3 4B", why: "Both run fully offline via Ollama/llama.cpp.", real: ["Hardware", "License", "Cost"], pending: ["Accuracy", "Speed", "Hallucination"] },
  { useCase: "3. Customer support", model: "Not yet determinable", why: "Needs the baseline benchmark to separate the 3 models.", real: [], pending: ["Accuracy", "Speed", "Hallucination"] },
  { useCase: "4. RAG", model: "TF-IDF retrieval (model TBD)", why: "Real 0.95 hit-rate@k, sub-ms latency. OOS/in-scope similarity gap is narrower than earlier claimed.", real: ["Retrieval accuracy", "Retrieval speed"], pending: ["Generation accuracy", "Generation speed"] },
  { useCase: "5. Industry-specific apps", model: "Not yet determinable", why: "Regulatory framing documented; model fit needs benchmark data.", real: [], pending: ["Accuracy", "Speed", "Hallucination"] },
  { useCase: "6. Mobile applications", model: "Gemma 3 4B (tentative)", why: "Smallest footprint — spec-sheet inference, not a measured on-device result.", real: ["Hardware"], pending: ["Accuracy", "Speed", "Hallucination"] },
  { useCase: "7. Website chatbots", model: "Not yet determinable", why: "Needs baseline numbers + cost analysis (local vs cloud).", real: [], pending: ["Accuracy", "Speed", "Hallucination", "Cost"] },
  { useCase: "8. Research/experimentation", model: "Qwen3-8B", why: "Largest context (131K), Apache 2.0, broadest fine-tuning support.", real: ["License", "Hardware"], pending: ["Accuracy", "Speed", "Hallucination"] },
];

const COLORS = ["#34d399", "#fbbf24", "#60a5fa"];

function Badge({ kind, children }) {
  const styles = kind === "real"
    ? "bg-emerald-500/15 text-emerald-400 border-emerald-500/30"
    : "bg-amber-500/10 text-amber-400 border-amber-500/25";
  return (
    <span className={`inline-block text-[10px] font-mono uppercase tracking-wide px-1.5 py-0.5 rounded border ${styles} mr-1 mb-1`}>
      {children}
    </span>
  );
}

function SectionLabel({ n, children }) {
  return (
    <div className="flex items-baseline gap-2 mb-3">
      <span className="font-mono text-emerald-400 text-xs">{n}</span>
      <h2 className="font-mono text-sm uppercase tracking-wide text-stone-200">{children}</h2>
    </div>
  );
}

export default function EvaluationDashboardWS5() {
  const [tab, setTab] = useState("overview");

  const realCount = MATRIX.reduce((s, r) => s + r.real.length, 0);
  const pendingCount = MATRIX.reduce((s, r) => s + r.pending.length, 0);

  return (
    <div className="bg-slate-950 min-h-screen text-stone-200 font-sans p-6">
      <div className="max-w-5xl mx-auto">
        <div className="text-[11px] tracking-widest uppercase text-emerald-400 font-mono mb-1">
          Workstream 5 — Evaluation Dashboard
        </div>
        <h1 className="font-mono text-2xl font-semibold text-stone-100 mb-2">
          What's measured. What's sourced. What's still pending.
        </h1>
        <p className="text-[13px] text-stone-400 leading-relaxed mb-6 max-w-2xl">
          Every number below traces to a real file in the repo — a retrieval log that
          actually ran, a dataset split that actually happened, or a model spec verified
          against an official license/model card. Nothing here is an estimated benchmark
          result; unrun experiments are marked <Badge kind="pending">pending</Badge> rather
          than filled in.
        </p>

        <div className="flex gap-4 mb-6 font-mono text-xs">
          <div className="bg-slate-900 border border-slate-800 rounded px-4 py-2.5">
            <div className="text-2xl font-bold text-emerald-400">{realCount}</div>
            <div className="text-stone-500 uppercase text-[10px]">real/sourced cells</div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded px-4 py-2.5">
            <div className="text-2xl font-bold text-amber-400">{pendingCount}</div>
            <div className="text-stone-500 uppercase text-[10px]">pending cells (need GPU run)</div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded px-4 py-2.5">
            <div className="text-2xl font-bold text-stone-200">0.95</div>
            <div className="text-stone-500 uppercase text-[10px]">retrieval hit-rate@k (real)</div>
          </div>
        </div>

        <div className="flex gap-1 mb-6 font-mono text-xs">
          {["overview", "retrieval", "models", "matrix"].map(t => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-3 py-1.5 rounded uppercase tracking-wide ${tab === t ? "bg-emerald-400 text-slate-900 font-semibold" : "bg-slate-900 text-stone-400 border border-slate-800 hover:text-stone-200"}`}
            >
              {t}
            </button>
          ))}
        </div>

        {tab === "overview" && (
          <div className="space-y-6">
            <div className="bg-slate-900 border border-slate-800 rounded p-5">
              <SectionLabel n="01">Fine-tuning dataset (Workstream 3, real run)</SectionLabel>
              <div className="flex flex-col md:flex-row gap-6 items-center">
                <div className="w-full md:w-56 h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={DATASET_SPLIT} dataKey="value" nameKey="name" outerRadius={80} label={(d) => `${d.name} (${d.value})`}>
                        {DATASET_SPLIT.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
                      </Pie>
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="text-[13px] text-stone-400 leading-relaxed">
                  <p className="mb-2"><Badge kind="real">real</Badge>50 self-authored banking support examples, cleaned and split 35/7/8 (seed 42), 0 duplicates removed, 0 leakage found.</p>
                  <p className="text-stone-500">Source: <code className="text-emerald-400">data/processed/finetuning/manifest.json</code></p>
                </div>
              </div>
            </div>

            <div className="bg-slate-900 border border-slate-800 rounded p-5">
              <SectionLabel n="02">Honest finding this dashboard surfaced</SectionLabel>
              <p className="text-[13px] text-stone-400 leading-relaxed">
                Re-deriving the out-of-scope similarity comparison directly from the log
                (rather than repeating the earlier rounded write-up) shows the out-of-scope
                query's score (<b className="text-stone-200">0.2674</b>) actually falls
                <b className="text-stone-200"> inside</b> the real in-scope hit range
                (<b className="text-stone-200">0.2651–0.6740</b>), not below it. Retrieval
                still gets the right document 19/20 times, but a fixed similarity threshold
                for out-of-scope detection would need a bigger, more diverse out-of-scope
                test set before it could be trusted.
              </p>
            </div>
          </div>
        )}

        {tab === "retrieval" && (
          <div className="space-y-6">
            <div className="bg-slate-900 border border-slate-800 rounded p-5">
              <SectionLabel n="03">Hit-rate@k — 20-query banking test set (real, executed)</SectionLabel>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={RETRIEVAL}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="k" stroke="#78716c" fontSize={12} />
                    <YAxis domain={[0, 1]} stroke="#78716c" fontSize={12} />
                    <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
                    <Bar dataKey="hitRate" fill="#34d399" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <p className="text-[12px] text-stone-500 mt-2">
                Flat at 0.95 across k=1..3 — retrieval quality doesn't change with k here.
                Avg latency: 0.90-0.92ms. Source: <code className="text-emerald-400">results/logs/retrieval_evaluation_all_k.txt</code>
              </p>
            </div>

            <div className="bg-slate-900 border border-slate-800 rounded p-5">
              <SectionLabel n="04">Out-of-scope vs in-scope similarity (real scores)</SectionLabel>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={OOS_GAP} layout="vertical" margin={{ left: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis type="number" domain={[0, 0.8]} stroke="#78716c" fontSize={12} />
                    <YAxis type="category" dataKey="label" stroke="#78716c" fontSize={11} width={140} />
                    <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
                    <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                      {OOS_GAP.map((d, i) => <Cell key={i} fill={i === 0 ? "#f87171" : "#34d399"} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {tab === "models" && (
          <div className="bg-slate-900 border border-slate-800 rounded p-5">
            <SectionLabel n="05">Verified model specs (Workstream 2 — sourced, not measured)</SectionLabel>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="text-[10px] uppercase text-stone-500 font-mono border-b border-slate-800">
                    <th className="text-left py-2 pr-3">Model</th>
                    <th className="text-left py-2 pr-3">Params</th>
                    <th className="text-left py-2 pr-3">Context</th>
                    <th className="text-left py-2 pr-3">License</th>
                    <th className="text-left py-2 pr-3">VRAM (Q4)</th>
                    <th className="text-left py-2 pr-3">Commercial use</th>
                    <th className="text-left py-2">Role</th>
                  </tr>
                </thead>
                <tbody>
                  {MODELS.map(m => (
                    <tr key={m.model} className="border-b border-slate-800/60">
                      <td className="py-2 pr-3 text-stone-200 font-medium">{m.model}</td>
                      <td className="py-2 pr-3 text-stone-400">{m.params}</td>
                      <td className="py-2 pr-3 text-stone-400">{m.ctx}</td>
                      <td className="py-2 pr-3 text-stone-400">{m.license}</td>
                      <td className="py-2 pr-3 text-stone-400">{m.vram}</td>
                      <td className="py-2 pr-3 text-stone-400">{m.commercial}</td>
                      <td className="py-2 text-stone-500">{m.role}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-[12px] text-stone-500 mt-3">
              Accuracy/speed/hallucination columns omitted here — all four remain
              <Badge kind="pending">pending</Badge> a real baseline run on GPU+Ollama hardware.
            </p>
          </div>
        )}

        {tab === "matrix" && (
          <div className="bg-slate-900 border border-slate-800 rounded p-5">
            <SectionLabel n="06">Final Recommendation Matrix (Section 21/27)</SectionLabel>
            <div className="space-y-3">
              {MATRIX.map(row => (
                <div key={row.useCase} className="border border-slate-800 rounded p-3">
                  <div className="flex flex-wrap items-baseline justify-between gap-2 mb-1">
                    <span className="text-stone-200 text-sm font-medium">{row.useCase}</span>
                    <span className="text-emerald-400 text-xs font-mono">{row.model}</span>
                  </div>
                  <p className="text-[12px] text-stone-400 mb-2 leading-relaxed">{row.why}</p>
                  <div>
                    {row.real.map(x => <Badge key={x} kind="real">{x}</Badge>)}
                    {row.pending.map(x => <Badge key={x} kind="pending">{x}</Badge>)}
                  </div>
                </div>
              ))}
            </div>
            <p className="text-[12px] text-stone-500 mt-4">
              Full write-up: <code className="text-emerald-400">documentation/final_recommendation_matrix.md</code>
            </p>
          </div>
        )}

        <div className="text-[11px] text-stone-600 mt-8 pt-4 border-t border-slate-800 leading-relaxed">
          Built by <code className="text-stone-500">evaluation/build_dashboard_tables.py</code> from
          real logs — re-run it after the baseline/prompting/fine-tuning/RAG-vs-non-RAG
          experiments to replace the pending badges with measured numbers.
        </div>
      </div>
    </div>
  );
}
