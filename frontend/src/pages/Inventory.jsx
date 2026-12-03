import { useEffect, useState } from "react";
import { api } from "../api";

const TIER_CLASS = { T0: "neutral", T1: "info", T2: "warn", T3: "bad" };

function Tier({ t }) {
  return t ? <span className={`pill ${TIER_CLASS[t]}`}>{t}</span> : <span className="pill bad">Blocked</span>;
}

export default function Inventory() {
  const [inv, setInv] = useState(null);
  const [err, setErr] = useState(null);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    const load = () => api.inventory().then(setInv).catch((e) => setErr(e.message));
    load();
    const id = setInterval(load, 4000);
    return () => clearInterval(id);
  }, []);

  if (err) return <div className="error-box">{err}</div>;
  if (!inv) return <p className="muted">Loading…</p>;

  const s = inv.summary;
  const tools = inv.tools.filter((t) => filter === "all" ? true : filter === "blocked" ? !t.approved : t.tier === filter);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Agent and tool inventory</h1>
          <p>Everything an AI can reach, who owns it, and how much authority it has. Built live from each MCP server's own tool discovery and the approved registry.</p>
        </div>
      </div>

      <div className="stats">
        <div className="card card-pad stat"><div className="card-title">AI agents</div><div className="big">{s.agents}</div><div className="small muted">plus {s.non_ai_actors} non-AI actor that can act (the executor)</div></div>
        <div className="card card-pad stat"><div className="card-title">MCP servers</div><div className="big">{s.mcp_servers}</div><div className="small muted">one per back-end system, each with a named owner</div></div>
        <div className="card card-pad stat"><div className="card-title">Tools</div><div className="big">{s.tools_approved} <span className="muted" style={{ fontSize: 14, fontWeight: 500 }}>approved</span></div><div className="small muted"><span className={`pill ${s.tools_blocked ? "bad" : "good"}`}>{s.tools_blocked} blocked</span> discovered but not in the registry</div></div>
        <div className="card card-pad stat"><div className="card-title">Highest tier any AI can reach</div><div className="big"><Tier t={s.highest_tier_for_ai} /> <span style={{ fontSize: 15, fontWeight: 600 }}>Propose</span></div><div className="small muted">No AI tool executes. Tier T3 is code only.</div></div>
      </div>

      <div className="gov">
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card">
            <div className="card-pad" style={{ paddingBottom: 6 }}><div className="card-title" style={{ margin: 0 }}>Agents and actors</div></div>
            <table className="tbl">
              <thead><tr><th>Name</th><th>Owner</th><th>Model lane</th><th>Identity</th><th>Reach</th></tr></thead>
              <tbody>
                {inv.agents.map((a) => (
                  <tr key={a.id}>
                    <td><b className="small">{a.name}</b><div className="small muted">{a.kind}</div><div className="small muted">{a.purpose}</div></td>
                    <td className="small">{a.owner}</td>
                    <td className="small">{a.model_lane}</td>
                    <td className="small">{a.identity}</td>
                    <td className="small"><Tier t={a.highest_tier} /> <span className="muted">{a.tools.length ? `${a.tools.length} tools` : "no tools"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <div className="card-pad" style={{ paddingBottom: 6 }}><div className="card-title" style={{ margin: 0 }}>MCP servers</div></div>
            <table className="tbl">
              <thead><tr><th>Server</th><th>System</th><th>Owner</th><th>Tools</th><th>Highest tier</th><th>Client data</th></tr></thead>
              <tbody>
                {inv.servers.map((v) => (
                  <tr key={v.id}>
                    <td className="mono">{v.path}</td>
                    <td className="small">{v.system}</td>
                    <td className="small">{v.owner}</td>
                    <td className="small">{v.tools_approved} approved{v.tools_blocked ? <> · <span className="pill bad">{v.tools_blocked} blocked</span></> : null}</td>
                    <td><Tier t={v.highest_tier} /></td>
                    <td className="small">{v.client_data ? "Yes" : "No"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <div className="card-pad row" style={{ paddingBottom: 6 }}>
              <div className="card-title" style={{ margin: 0 }}>Tools</div>
              <div className="spacer" />
              {[["all", "All"], ["T0", "T0"], ["T1", "T1"], ["T2", "T2"], ["blocked", "Blocked"]].map(([k, l]) => (
                <button key={k} className={`btn sm ${filter === k ? "primary" : ""}`} onClick={() => setFilter(k)}>{l}</button>
              ))}
            </div>
            <table className="tbl">
              <thead><tr><th>Tool</th><th>Tier</th><th>Who may use it</th><th>Calls since reset</th></tr></thead>
              <tbody>
                {tools.map((t) => {
                  const u = t.usage || {};
                  return (
                    <tr key={t.key}>
                      <td><div className="mono">{t.key}</div><div className="small muted" style={{ maxWidth: 440 }}>{t.approved ? t.description : "Exists on the server. Never shown to any model."}</div></td>
                      <td><Tier t={t.tier} /><div className="small muted" style={{ marginTop: 3 }}>{t.kind || ""}</div></td>
                      <td className="small">{t.approved ? <>{t.roles.join(", ")}{t.consent_gated && <div className="muted">+ client consent</div>}</> : <span className="pill bad">Not approved</span>}</td>
                      <td className="small">{(u.allowed || 0) + (u.masked || 0) + (u.flagged || 0) + (u.denied || 0) === 0 ? <span className="muted">none yet</span> : <>{(u.allowed || 0) + (u.masked || 0)} allowed{u.flagged ? ` · ${u.flagged} flagged` : ""}{u.denied ? ` · ${u.denied} denied` : ""}</>}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card card-pad">
            <div className="card-title">Tiers: how much authority a tool has</div>
            {Object.entries(inv.tiers).map(([id, t]) => (
              <div key={id} style={{ marginBottom: 12 }}>
                <div className="row"><Tier t={id} /><b className="small">{t.name}</b></div>
                <div className="small muted" style={{ margin: "3px 0" }}>{t.rule}</div>
                <div className="row" style={{ flexWrap: "wrap", gap: 4 }}>{t.controls.map((c) => <span key={c} className="chip">{c}</span>)}</div>
              </div>
            ))}
            <div className="small muted">Demo tiering. Each tier lists the controls the gateway applies on every call. Align it to ARMOR's agentic security guidance before using it with a customer.</div>
          </div>
        </div>
      </div>
    </>
  );
}
