"""
ARMOR ALIGNMENT — how this app's controls map to WWT's ARMOR framework.

ARMOR (AI Readiness Model for Operational Resilience) is WWT's vendor-agnostic
AI security framework. It has seven domains. This file is the single place that
says which ARMOR domain each gateway control belongs to, so that:

  * every gateway decision on the Governance console carries an ARMOR domain,
  * every audit record shows which domains were exercised,
  * the ARMOR scorecard and the red-team battery report per domain, and
  * the deck and the app say the same thing.

Plain data on purpose (like policy.py): readable on screen and in a review.
The domain names follow WWT's published ARMOR material. The CONTROL -> DOMAIN
assignment below is this demo's own mapping, not an official ARMOR artefact.
"""

# Order follows WWT's ARMOR domain list.
ARMOR_DOMAINS = {
    "grc": {
        "short": "GRC",
        "name": "Governance, Risk & Compliance",
        "summary": "Policy, accountability, human oversight and audit evidence across the AI lifecycle.",
        "coverage": "demonstrated",
        "in_demo": [
            "Policy as one readable, versioned file",
            "Kill switch: AI off instantly",
            "Read/act separation: the model proposes, humans approve, code acts",
            "Client approval, plus supervisor co-sign above the threshold",
            "One audit evidence record per request",
            "Agent and tool inventory with tiers",
        ],
        "production": [
            "Policy engine (OPA) with versioned, reviewed policies",
            "WORM audit storage and SIEM export",
            "Control mapping to NIST AI RMF, ISO 42001 and OSFI E-23",
        ],
    },
    "secure_ai_ops": {
        "short": "OPS",
        "name": "Secure AI Operations",
        "summary": "Runtime monitoring, logging and automated response for live AI systems.",
        "coverage": "partial",
        "in_demo": [
            "Every gateway decision logged live on the Governance console",
            "Per-employee rate limit",
            "Egress meter per model lane",
            "Repeatable red-team battery with a scorecard",
        ],
        "production": [
            "SIEM, tracing and anomaly detection on gateway events",
            "Automated response playbooks",
            "Continuous evals and drift monitoring",
        ],
    },
    "model_protection": {
        "short": "MODEL",
        "name": "Model Protection",
        "summary": "Defences for models against injection, misuse and adversarial input.",
        "coverage": "partial",
        "in_demo": [
            "Injection scan on every free-text field (pattern matching)",
            "Untrusted data passed to the model with a warning",
            "The model has no tool that can move money, so a successful injection cannot act",
        ],
        "production": [
            "In-perimeter guard model (e.g. Llama Guard, NeMo Guardrails)",
            "Output filters and evals before each release",
            "Adversarial testing as a release gate",
        ],
    },
    "sdlc": {
        "short": "SDLC",
        "name": "Secure Software Development Lifecycle",
        "summary": "Security built into the AI build pipeline: tools, code and releases.",
        "coverage": "partial",
        "in_demo": [
            "Approved tool registry: a new MCP tool needs a policy change",
            "A discovered but unapproved tool is never shown to a model",
            "The red-team battery doubles as a repeatable conformance test",
        ],
        "production": [
            "Battery runs in CI on every gateway, policy or MCP change",
            "MCP server scanning, signing and a registry",
            "Versioned prompts and model releases",
        ],
    },
    "infrastructure": {
        "short": "INFRA",
        "name": "Infrastructure Security",
        "summary": "Network, platform and hardware controls under the AI workload.",
        "coverage": "production",
        "in_demo": [
            "Not demonstrated: gateway and MCP servers share one process",
        ],
        "production": [
            "Gateway as its own service; network segmentation",
            "mTLS between gateway and MCP servers",
            "Keys in an HSM or KMS; on-prem model serving",
        ],
    },
    "identity": {
        "short": "IDENT",
        "name": "Identity Security",
        "summary": "Human, machine and agent identities: who or what may do which thing.",
        "coverage": "demonstrated",
        "in_demo": [
            "Role-based tool access, hidden before the model sees it",
            "Every call bound to the client open on screen",
            "60-second on-behalf-of pass per server, tool and client",
            "MCP servers refuse any call without a valid gateway pass",
            "Approvals signed over the action hash; executor re-verifies",
        ],
        "production": [
            "Enterprise IdP (Entra ID, Okta) with MFA and passkeys",
            "Workload identity for agents and MCP servers",
            "Secrets management and zero standing privilege",
        ],
    },
    "data": {
        "short": "DATA",
        "name": "Data Security",
        "summary": "Classification, minimisation, masking and control of where data goes.",
        "coverage": "demonstrated",
        "in_demo": [
            "Model lanes chosen by code: client data stays on the private lane",
            "Data guard blocks client identifiers before the external lane",
            "PII masked before any model sees a result",
            "Client consent enforced per data domain",
            "Egress metered per lane",
        ],
        "production": [
            "DLP and tokenisation in the gateway",
            "Data classification labels carried through MCP",
            "Encryption keys in an HSM or KMS",
        ],
    },
}

COVERAGE_LABELS = {
    "demonstrated": "Demonstrated",
    "partial": "Partial",
    "production": "Production only",
}

# control id -> (label, ARMOR domain). Every gateway decision names one control.
CONTROLS = {
    "kill_switch":        ("Kill switch", "grc"),
    "human_oversight":    ("Human approval gate", "grc"),
    "proposal_freeze":    ("Proposal frozen with a SHA-256 hash", "grc"),
    "rate_limit":         ("Rate limit", "secure_ai_ops"),
    "decision_log":       ("Decision log", "secure_ai_ops"),
    "egress_meter":       ("Egress meter", "secure_ai_ops"),
    "mcp_error":          ("MCP server fault", "secure_ai_ops"),
    "injection_scan":     ("Injection scan", "model_protection"),
    "tool_registry":      ("Approved tool registry", "sdlc"),
    "role_access":        ("Role access", "identity"),
    "tool_filter":        ("Tool list filtered before the model", "identity"),
    "client_binding":     ("Bound to the open client", "identity"),
    "obo_pass":           ("On-behalf-of pass", "identity"),
    "mcp_pass_check":     ("MCP server pass check", "identity"),
    "approval_integrity": ("Approval signature and hash check", "identity"),
    "lane_check":         ("Lane check", "data"),
    "lane_routing":       ("Lane routing", "data"),
    "data_guard":         ("Data guard", "data"),
    "consent":            ("Client consent", "data"),
    "pii_masking":        ("PII masking", "data"),
}

# Plain-English tiers used by the inventory page. Demo tiering: align to
# ARMOR's agentic security guidance before using it with a customer.
TIERS = {
    "T0": {
        "name": "Read, no client data",
        "rule": "Market news, rates, bank policies.",
        "controls": ["Approved registry", "Decision log"],
    },
    "T1": {
        "name": "Read client data",
        "rule": "Returns one client's data, masked.",
        "controls": ["Approved registry", "Role access", "Client consent", "Bound to open client",
                     "On-behalf-of pass", "PII masking", "Injection scan", "Decision log"],
    },
    "T2": {
        "name": "Propose an action",
        "rule": "Prepares an action. Executes nothing.",
        "controls": ["All T1 controls", "Proposal frozen with a hash", "Client approval",
                     "Supervisor co-sign above the threshold"],
    },
    "T3": {
        "name": "Act on a system of record",
        "rule": "Never exposed to any model. Only the deterministic executor acts.",
        "controls": ["No MCP tool, no model access", "Re-verifies every approval", "Idempotent, with compensation"],
    },
}


def domain_of(control: str | None) -> str | None:
    c = CONTROLS.get(control or "")
    return c[1] if c else None


def control_label(control: str | None) -> str | None:
    c = CONTROLS.get(control or "")
    return c[0] if c else None


def controls_by_domain() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {d: [] for d in ARMOR_DOMAINS}
    for cid, (label, dom) in CONTROLS.items():
        out[dom].append({"id": cid, "label": label})
    return out
