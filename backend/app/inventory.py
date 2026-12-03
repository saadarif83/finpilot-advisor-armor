"""
AGENT AND TOOL INVENTORY — what AI can reach, who owns it, and how risky it is.

ARMOR starts with an inventory: you cannot govern an agent, tool or MCP server
you cannot list. This page is built live from the MCP servers' own tool
discovery plus the approved registry in policy.py, so a tool somebody adds to
a server shows up here as "blocked" until the policy approves it.

Tiering here is this demo's own simple scheme (see armor.TIERS). Align it to
ARMOR's agentic security guidance before using it with a customer.
"""
from app import armor, policy
from app.gateway import events

MCP_SERVER_META = {
    "core":     {"system": "Core banking (deposits)",                  "owner": "Retail Operations"},
    "cards":    {"system": "Card platform",                            "owner": "Cards"},
    "mortgage": {"system": "Mortgage servicing",                       "owner": "Lending"},
    "wealth":   {"system": "Wealth platform (TFSA, RRSP, RESP)",       "owner": "Wealth Management"},
    "profile":  {"system": "Client profile / KYC (CRM)",               "owner": "Client Experience"},
    "research": {"system": "Market and policy research (no client data)", "owner": "Investment Research / Compliance"},
    "advice":   {"system": "Advice planning (propose only)",           "owner": "Advice Desk"},
}

TIER_ORDER = {"T0": 0, "T1": 1, "T2": 2, "T3": 3}


def tier_of(meta: dict) -> str:
    if meta["kind"] == "propose":
        return "T2"
    return "T1" if meta["client_data"] else "T0"


def build(discovered: dict) -> dict:
    usage = events.tool_usage()
    tools = []
    for key in sorted(set(discovered) | set(policy.TOOL_REGISTRY)):
        meta = policy.TOOL_REGISTRY.get(key)
        server, name = key.split(".", 1)
        row = {
            "key": key, "server": server, "name": name,
            "description": (discovered.get(key) or {}).get("description", ""),
            "approved": meta is not None,
            "usage": usage.get(key, {}),
        }
        if meta:
            tier = tier_of(meta)
            row |= {
                "kind": meta["kind"], "tier": tier, "client_data": meta["client_data"],
                "consent_gated": meta["domain"] in policy.CONSENT_GATED_DOMAINS,
                "roles": [policy.ROLE_LABELS[r] for r in policy.ROLE_DOMAINS if policy.role_allows(r, key)[0]],
                "controls": armor.TIERS[tier]["controls"],
                "status": "Approved",
            }
        else:
            row |= {"kind": None, "tier": None, "client_data": None, "consent_gated": False, "roles": [],
                    "controls": [], "status": "Blocked: discovered on the server, not in the approved registry"}
        tools.append(row)

    servers = []
    for sid, meta in MCP_SERVER_META.items():
        mine = [t for t in tools if t["server"] == sid]
        approved = [t for t in mine if t["approved"]]
        top = max((t["tier"] for t in approved), key=lambda t: TIER_ORDER[t], default=None)
        servers.append({
            "id": sid, "path": f"/mcp/{sid}", **meta,
            "tools_total": len(mine), "tools_approved": len(approved),
            "tools_blocked": len(mine) - len(approved),
            "highest_tier": top, "client_data": any(t["client_data"] for t in approved),
        })

    client_tools = sorted(k for k, m in policy.TOOL_REGISTRY.items())
    research_tools = sorted(k for k, m in policy.TOOL_REGISTRY.items() if not m["client_data"])
    agents = [
        {"id": "copilot-client", "name": "Advisor copilot, client mode", "kind": "AI agent",
         "owner": "Advice Desk", "model_lane": "Private lane (inside the perimeter)",
         "identity": "Acts for the signed-in employee; a 60-second pass per call",
         "purpose": "Reads one client's data and prepares proposals for people to approve.",
         "tools": client_tools, "highest_tier": "T2"},
        {"id": "copilot-research", "name": "Research assistant, research mode", "kind": "AI agent",
         "owner": "Investment Research / Compliance", "model_lane": "External lane (no client data, ever)",
         "identity": "Acts for the signed-in employee; no client data in scope",
         "purpose": "Answers general questions on rates, news and bank policy.",
         "tools": research_tools, "highest_tier": "T0"},
        {"id": "executor", "name": "Deterministic executor", "kind": "Code, not an agent",
         "owner": "Platform and Security", "model_lane": "None: no model inside",
         "identity": "Runs only after every required approval verifies",
         "purpose": "The only code that moves money. No MCP tool reaches it.",
         "tools": [], "highest_tier": "T3"},
    ]
    return {
        "summary": {
            "agents": sum(1 for a in agents if a["kind"] == "AI agent"),
            "non_ai_actors": sum(1 for a in agents if a["kind"] != "AI agent"),
            "mcp_servers": len(servers),
            "tools_approved": sum(1 for t in tools if t["approved"]),
            "tools_blocked": sum(1 for t in tools if not t["approved"]),
            "highest_tier_for_ai": "T2",
        },
        "agents": agents, "servers": servers, "tools": tools,
        "tiers": armor.TIERS,
    }
