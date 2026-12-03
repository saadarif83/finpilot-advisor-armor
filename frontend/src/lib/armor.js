// ARMOR = WWT's AI Readiness Model for Operational Resilience. Seven domains.
// The control -> domain mapping lives in the backend (backend/app/armor.py);
// this file only holds how a domain looks.
export const ARMOR_ORDER = ["grc", "secure_ai_ops", "model_protection", "sdlc", "infrastructure", "identity", "data"];

export const ARMOR = {
  grc:              { short: "GRC",   name: "Governance, Risk & Compliance",         color: "#6d3fd6" },
  secure_ai_ops:    { short: "OPS",   name: "Secure AI Operations",                  color: "#0b7a8f" },
  model_protection: { short: "MODEL", name: "Model Protection",                      color: "#c2410c" },
  sdlc:             { short: "SDLC",  name: "Secure Software Development Lifecycle", color: "#8a6a00" },
  infrastructure:   { short: "INFRA", name: "Infrastructure Security",               color: "#475569" },
  identity:         { short: "IDENT", name: "Identity Security",                     color: "#0b5fd3" },
  data:             { short: "DATA",  name: "Data Security",                         color: "#0a7d32" },
};

export const COVERAGE_PILL = { demonstrated: "good", partial: "warn", production: "neutral" };
