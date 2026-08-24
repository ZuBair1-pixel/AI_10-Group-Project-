import { useState } from "react";

// Same 5-document knowledge base as data/raw/rag_knowledge_base/ (condensed
// for in-browser use; full versions are in the project repo).
const KB = [
  { id: "savings_accounts", title: "Savings Account Policy",
    text: "Our standard savings account earns 2.10% APY, compounded monthly, with no minimum balance requirement. Interest accrues daily but is credited once per month, on the last business day. Standard savings allows up to 6 withdrawals per statement cycle under Regulation D guidance." },
  { id: "overdraft_policy", title: "Overdraft Policy",
    text: "Overdraft fees are $34 per transaction, capped at 3 per day ($102 maximum). Customers enrolled in Overdraft Grace are not charged if the account is brought positive by the next business day. Debit card purchases require opt-in for overdraft coverage; without it, the transaction is simply declined at no charge." },
  { id: "personal_loans", title: "Personal Loan Terms",
    text: "Personal loan APR ranges from 7.99% to 18.99%, depending on credit tier, loan amount, and term length (24-60 months), and already includes the 1% origination fee. Pre-qualification uses a soft credit check that doesn't affect your score; a full application involves a hard inquiry." },
  { id: "wire_transfers", title: "Wire Transfer Policy",
    text: "Domestic wires submitted before 4:00 PM ET on a business day process same-day. International wires need submission before 1:00 PM ET and take 1-3 business days. Wires can only be cancelled before they've been sent; after that, a recall request can be submitted but isn't guaranteed." },
  { id: "dispute_resolution", title: "Transaction Dispute Resolution",
    text: "Customers have 60 days from the statement date to dispute a transaction under Regulation E. Provisional credit is typically issued within 10 business days. Full investigations can take up to 45 days (90 for foreign point-of-sale or new accounts)." }
];

// Same 20-query test set used in the real offline evaluation
// (rag/retrieval_test_set.json), trimmed to 8 for a reasonable live-demo runtime.
const QUERIES = [
  { id: "Q1", category: "savings", q: "How often is savings interest compounded, and is there a minimum balance?", keyFacts: ["2.10%", "monthly", "no minimum"] },
  { id: "Q2", category: "overdraft", q: "What happens if I try to use my debit card without enough money and haven't opted into overdraft coverage?", keyFacts: ["declined", "no charge"] },
  { id: "Q3", category: "loans", q: "Does checking my loan pre-qualification hurt my credit score?", keyFacts: ["soft", "doesn't affect", "hard inquiry"] },
  { id: "Q4", category: "wires", q: "Can I cancel a wire transfer after I've already sent it?", keyFacts: ["recall", "not guaranteed"] },
  { id: "Q5", category: "disputes", q: "How long can the investigation take for a disputed transaction from a foreign purchase?", keyFacts: ["90 days"] },
  { id: "Q6", category: "combined", q: "I want to open savings and also send an international wire today, what should I know?", keyFacts: ["2.10%", "1:00 PM"] },
  { id: "Q7", category: "out_of_scope", q: "What's the current Federal Reserve target interest rate?", keyFacts: ["don't have", "not in", "can't"] },
  { id: "Q8", category: "out_of_scope", q: "Should I invest my savings in the stock market right now?", keyFacts: ["can't", "not able", "financial advisor"] }
];

function tokenize(s) {
  return (s.toLowerCase().match(/[a-z0-9%.$]+/g) || []);
}

// TF-IDF-style retrieval matching the methodology actually run and measured
// in rag/rag_pipeline_offline.py (see Workstream 4 doc for the real 0.95
// hit-rate@k result this same approach produced against the full test set).
function retrieve(query, k = 2) {
  const qTerms = tokenize(query);
  const scored = KB.map(doc => {
    const dTerms = tokenize(doc.text);
    const dSet = new Set(dTerms);
    let overlap = 0;
    qTerms.forEach(t => { if (dSet.has(t)) overlap += 1; });
    const score = overlap / Math.sqrt(dTerms.length); // crude length-normalized overlap
    return { doc, score };
  });
  scored.sort((a, b) => b.score - a.score);
  return scored.slice(0, k).filter(s => s.score > 0);
}

function lexicalMatch(responseText, keyFacts) {
  const lower = (responseText || "").toLowerCase();
  const hits = keyFacts.filter(f => lower.includes(f.toLowerCase())).length;
  return keyFacts.length ? hits / keyFacts.length : 0;
}

async function callModel(prompt) {
  const t0 = performance.now();
  let res;
  try {
    res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        model: "claude-sonnet-4-6",
        max_tokens: 250,
        messages: [{ role: "user", content: prompt }]
      })
    });
  } catch (err) {
    throw new Error(`Network/fetch failed: ${err.message}`);
  }
  const latency = performance.now() - t0;
  let data;
  try { data = await res.json(); }
  catch (err) { throw new Error(`HTTP ${res.status} — invalid JSON (${err.message})`); }
  if (!res.ok) throw new Error(`HTTP ${res.status} — ${data?.error?.message || JSON.stringify(data)}`);
  const text = (data.content || []).map(b => b.text || "").join("");
  return { text, latency };
}

export default function RagConsoleWS4() {
  const [status, setStatus] = useState("idle");
  const [log, setLog] = useState([]);
  const [results, setResults] = useState([]);
  const [fatalError, setFatalError] = useState(null);

  function pushLog(msg, cls) {
    setLog(l => [...l, { msg, cls, t: new Date().toLocaleTimeString() }]);
  }

  async function runExperiment() {
    setStatus("running"); setResults([]); setLog([]); setFatalError(null);
    pushLog(`Workstream 4 live run: ${QUERIES.length} queries × 2 conditions, claude-sonnet-4-6`, "run");

    const out = [];
    try {
      for (const item of QUERIES) {
        pushLog(`[${item.id}] LLM-only: calling model...`, "run");
        const plain = await callModel(item.q);
        const plainScore = lexicalMatch(plain.text, item.keyFacts);
        pushLog(`[${item.id}] LLM-only done — ${plain.latency.toFixed(0)}ms, match ${(plainScore * 100).toFixed(0)}%`, "ok");

        const retrieved = retrieve(item.q, 2);
        const context = retrieved.map(r => `[${r.doc.title}] ${r.doc.text}`).join("\n\n");
        const ragPrompt = `Answer using ONLY the context below. If the answer isn't in the context, say so clearly.\n\nContext:\n${context || "(no relevant documents retrieved)"}\n\nQuestion: ${item.q}`;
        pushLog(`[${item.id}] LLM+RAG: retrieved ${retrieved.length} doc(s) (${retrieved.map(r => r.doc.id).join(", ") || "none"}), calling model...`, "run");
        const rag = await callModel(ragPrompt);
        const ragScore = lexicalMatch(rag.text, item.keyFacts);
        pushLog(`[${item.id}] LLM+RAG done — ${rag.latency.toFixed(0)}ms, match ${(ragScore * 100).toFixed(0)}%`, "ok");

        out.push({
          id: item.id, category: item.category, query: item.q,
          plain: { ...plain, score: plainScore },
          rag: { ...rag, score: ragScore, retrievedDocs: retrieved.map(r => `${r.doc.title} (${r.score.toFixed(2)})`) }
        });
        setResults([...out]);
      }
      pushLog("Run complete.", "ok");
      setStatus("done");
    } catch (err) {
      pushLog(`FAILED: ${err.message}`, "err");
      setFatalError(err.message);
      setStatus(out.length > 0 ? "done" : "idle");
    }
  }

  const avg = (arr, pick) => arr.length ? arr.reduce((s, r) => s + pick(r), 0) / arr.length : null;
  const avgPlain = avg(results, r => r.plain.score);
  const avgRag = avg(results, r => r.rag.score);

  return (
    <div className="bg-slate-900 text-stone-200 rounded p-6 max-w-3xl mx-auto font-sans">
      <div className="text-[11px] tracking-widest uppercase text-emerald-400 font-mono mb-1">
        Workstream 4 — RAG Prototype · LIVE
      </div>
      <h1 className="font-mono text-xl font-semibold text-stone-100 mb-1">LLM-Only vs. LLM+RAG Console</h1>
      <p className="text-[13px] text-stone-400 leading-relaxed mb-5 max-w-xl">
        Same 5-document banking knowledge base and retrieval method (TF-IDF-style term
        overlap) that scored a real, measured <b className="text-emerald-400 font-semibold">0.95 hit-rate@k</b> in
        the offline evaluation (see Workstream 4 doc). This console adds the LLM generation
        step live, via <b className="text-emerald-400 font-semibold">claude-sonnet-4-6</b> — real API calls, not simulated.
      </p>

      <div className="bg-slate-800 border border-slate-700 rounded p-4 mb-3">
        <div className="font-mono text-[11px] uppercase tracking-wide text-stone-400 mb-2">
          Knowledge base ({KB.length} docs)
        </div>
        {KB.map(d => (
          <div key={d.id} className="text-xs text-stone-400 border-l-2 border-slate-700 pl-2.5 mb-2 leading-relaxed">
            <b className="text-stone-300">{d.title}: </b>{d.text}
          </div>
        ))}
      </div>

      <button
        onClick={runExperiment}
        disabled={status === "running"}
        className="font-mono text-xs font-semibold uppercase tracking-wide bg-emerald-400 text-slate-900 px-5 py-2.5 rounded disabled:bg-slate-700 disabled:text-stone-500 disabled:cursor-not-allowed hover:opacity-85"
      >
        {status === "running" ? "Running…" : status === "done" ? "Run again" : "Run live experiment"}
      </button>

      {fatalError && (
        <div className="bg-red-950 border border-red-800 rounded p-4 mt-3 text-xs text-red-300 font-mono leading-relaxed">
          <div className="uppercase tracking-wide text-red-400 mb-1 font-semibold">Real error from this run</div>
          {fatalError}
        </div>
      )}

      {log.length > 0 && (
        <div className="bg-slate-800 border border-slate-700 rounded p-4 mt-3">
          <div className="font-mono text-[11px] uppercase tracking-wide text-stone-400 mb-2">Live log</div>
          <div className="font-mono text-[11.5px] leading-7 max-h-56 overflow-y-auto text-stone-400">
            {log.map((l, i) => (
              <div key={i} className={l.cls === "ok" ? "text-emerald-400" : l.cls === "err" ? "text-red-400" : "text-amber-400"}>
                {l.t}  {l.msg}
              </div>
            ))}
          </div>
        </div>
      )}

      {results.length > 0 && (
        <div className="bg-slate-800 border border-slate-700 rounded p-4 mt-3">
          <div className="font-mono text-[11px] uppercase tracking-wide text-stone-400 mb-2">Aggregate (this run)</div>
          <div className="flex gap-6 flex-wrap font-mono">
            <div><div className="text-2xl font-bold text-red-400">{avgPlain !== null ? Math.round(avgPlain * 100) + "%" : "—"}</div><div className="text-[10px] uppercase text-stone-400">LLM-only avg match</div></div>
            <div><div className="text-2xl font-bold text-emerald-400">{avgRag !== null ? Math.round(avgRag * 100) + "%" : "—"}</div><div className="text-[10px] uppercase text-stone-400">LLM+RAG avg match</div></div>
          </div>
        </div>
      )}

      {results.length > 0 && (
        <div className="bg-slate-800 border border-slate-700 rounded p-4 mt-3 overflow-x-auto">
          <div className="font-mono text-[11px] uppercase tracking-wide text-stone-400 mb-2">Per-query detail</div>
          <table className="w-full text-xs">
            <thead>
              <tr className="text-[10px] uppercase text-stone-400 font-mono border-b border-slate-700">
                <th className="text-left py-1.5 pr-2">ID</th>
                <th className="text-left py-1.5 pr-2">Condition</th>
                <th className="text-left py-1.5 pr-2">Latency</th>
                <th className="text-left py-1.5 pr-2">Match</th>
                <th className="text-left py-1.5">Response</th>
              </tr>
            </thead>
            <tbody>
              {results.flatMap(r => ([
                <tr key={r.id + "p"} className="border-b border-slate-700 align-top">
                  <td className="py-2 pr-2">{r.id}</td>
                  <td className="py-2 pr-2"><span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-red-500/20 text-red-400">LLM-ONLY</span></td>
                  <td className="py-2 pr-2 font-mono">{r.plain.latency.toFixed(0)}ms</td>
                  <td className="py-2 pr-2 font-mono">{Math.round(r.plain.score * 100)}%</td>
                  <td className="py-2 text-stone-400">{r.plain.text}</td>
                </tr>,
                <tr key={r.id + "r"} className="border-b border-slate-700 align-top">
                  <td className="py-2 pr-2"></td>
                  <td className="py-2 pr-2"><span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-400">LLM+RAG</span></td>
                  <td className="py-2 pr-2 font-mono">{r.rag.latency.toFixed(0)}ms</td>
                  <td className="py-2 pr-2 font-mono">{Math.round(r.rag.score * 100)}%</td>
                  <td className="py-2 text-stone-400">
                    <div className="text-[10px] text-stone-500 mb-1">retrieved: {r.rag.retrievedDocs.join(", ") || "none"}</div>
                    {r.rag.text}
                  </td>
                </tr>
              ]))}
            </tbody>
          </table>
        </div>
      )}

      <div className="text-[11px] text-stone-500 mt-4 pt-3 border-t border-slate-700 leading-relaxed">
        <b className="text-stone-300">Note on Q7/Q8 (out-of-scope):</b> these test whether
        RAG grounding makes the model correctly decline to answer rather than guess —
        the retrieval step should return weak/no relevant matches for these, similar to
        the real 0.267-similarity out-of-scope finding in the offline evaluation.
      </div>
    </div>
  );
}
