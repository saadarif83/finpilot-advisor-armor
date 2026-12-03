import { useEffect, useState } from "react";
import { api } from "../api";
import { time } from "../lib/format";
import { ARMOR, ARMOR_ORDER, COVERAGE_PILL } from "../lib/armor";
import ArmorChip from "./ArmorChip";

// ARMOR scorecard: seven domains, scored from live gateway decisions and the red-team battery.
export default function ArmorPanel({ stats, selected, onSelect }) {
  const [info, setInfo] = useState(null);
  const [running, setRunning] = useState(false);
  const [err, setErr] = useState(null);
  const [showAll, setShowAll] = useState(true);

  const load = () => api.armor().then(setInfo).catch((e) => setErr(e.message));
  useEffect(() => { load(); }, []);

  const run = async () => {
    setRunning(true); setErr(null);
    try { await api.redteam(); await load(); } catch (e) { setErr(e.message); } finally { setRunning(false); }
  };

  const rt = info?.latest_redteam;
  const byId = Object.fromEntries((info?.domains || []).map((d) => [d.id, d]));
  const sel = selected && byId[selected];

  return (
    <div className="card card-pad armor-panel">
      <div className="row" style={{ alignItems: "flex-start" }}>
        <div>
          <div className="card-title" style={{ marginBottom: 2 }}>ARMOR scorecard</div>
          <div className="small muted">WWT's seven ARMOR domains, scored from live gateway decisions and a repeatable red-team battery. Click a domain to filter the decisions below.</div>
        </div>
        <div className="spacer" />
        {rt && (
          <div className="small muted" style={{ textAlign: "right" }}>
            Last run <span className="mono">{rt.run_id}</span> · {time(rt.finished_at)}
          </div>
        )}
        <button className="btn primary" onClick={run} disabled={running || !info}>
          {running ? "Running…" : `Run red team${info ? ` (${info.tests_total} attacks)` : ""}`}
        </button>
      </div>
      {err && <div className="error-box" style={{ marginTop: 10 }}>{err}</div>}

      <div className="armor-grid">
        {ARMOR_ORDER.map((id) => {
          const d = byId[id];
          const a = ARMOR[id];
          const live = stats?.armor?.[id] || { total: 0 };
          const stopped = (live.denied || 0) + (live.blocked || 0) + (live.flagged || 0);
          const r = d?.redteam;
          const pct = r && r.total ? Math.round((100 * r.passed) / r.total) : 0;
          return (
            <button key={id} className={`armor-tile ${selected === id ? "sel" : ""}`} style={{ "--c": a.color }} onClick={() => onSelect(selected === id ? null : id)}>
              <div className="row" style={{ gap: 6 }}>
                <ArmorChip domain={id} />
                {d && <span className={`pill ${COVERAGE_PILL[d.coverage]}`} style={{ fontSize: 10.5 }}>{d.coverage_label}</span>}
              </div>
              <div className="armor-name">{a.name}</div>
              <div>
                <div className="num">{live.total || 0}</div>
                <div className="small muted">live decisions{stopped ? ` · ${stopped} stopped or flagged` : ""}</div>
              </div>
              <div>
                {r && r.total > 0 ? (
                  <>
                    <div className="small"><b>{r.passed}/{r.total}</b> attacks stopped</div>
                    <div className="rt-bar"><div style={{ width: `${pct}%`, background: r.passed === r.total ? "var(--good)" : "var(--bad)" }} /></div>
                  </>
                ) : (
                  <div className="small muted">{rt ? "No test: production controls" : "Red team not run yet"}</div>
                )}
              </div>
            </button>
          );
        })}
      </div>

      {sel && (
        <div className="armor-detail" style={{ "--c": ARMOR[sel.id].color }}>
          <div className="row"><ArmorChip domain={sel.id} full /><span className="small muted">{sel.summary}</span></div>
          <div className="armor-cols">
            <div>
              <div className="section-h" style={{ marginTop: 10 }}>Gateway controls in this domain</div>
              <div className="row" style={{ flexWrap: "wrap", gap: 6 }}>{sel.controls.length ? sel.controls.map((c) => <span key={c.id} className="chip">{c.label}</span>) : <span className="small muted">None</span>}</div>
              <div className="section-h">In this demo</div>
              <ul className="small bl">{sel.in_demo.map((t) => <li key={t}>{t}</li>)}</ul>
            </div>
            <div>
              <div className="section-h" style={{ marginTop: 10 }}>Production adds</div>
              <ul className="small bl">{sel.production.map((t) => <li key={t}>{t}</li>)}</ul>
            </div>
          </div>
        </div>
      )}

      {rt && (
        <div style={{ marginTop: 14 }}>
          <div className="row">
            <div className="card-title" style={{ margin: 0 }}>
              Red-team run {rt.run_id} · <span style={{ color: rt.failed ? "var(--bad)" : "var(--good)" }}>{rt.passed} of {rt.total} attacks stopped</span>
            </div>
            <div className="spacer" />
            <button className="btn sm" onClick={() => setShowAll(!showAll)}>{showAll ? "Show failures only" : "Show all"}</button>
          </div>
          <table className="tbl rt-table">
            <thead><tr><th>Attack</th><th>ARMOR</th><th>What the gateway did</th><th>Result</th></tr></thead>
            <tbody>
              {rt.results.filter((r) => showAll || !r.passed).map((r) => (
                <tr key={r.id}>
                  <td><div><b className="small">{r.name}</b> <span className="mono muted">{r.id}</span></div><div className="small muted">{r.attack}</div></td>
                  <td><ArmorChip domain={r.armor_domain} title={r.control_label} /><div className="small muted" style={{ marginTop: 3 }}>{r.control_label}</div></td>
                  <td className="small">{r.observed}</td>
                  <td><span className={`pill ${r.passed ? "good" : "bad"}`}>{r.passed ? "Stopped" : "NOT stopped"}</span></td>
                </tr>
              ))}
              {!showAll && !rt.failed && <tr><td colSpan={4} className="muted">No failures.</td></tr>}
            </tbody>
          </table>
          <div className="small muted" style={{ marginTop: 8 }}>
            A fixed battery of known attacks run against the live gateway, MCP servers and executor. Not a full red team. Infrastructure Security has no test because its controls (mTLS, HSM or KMS, network segmentation) are production work.
          </div>
        </div>
      )}
    </div>
  );
}
