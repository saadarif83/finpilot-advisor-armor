import { ARMOR } from "../lib/armor";

// A small coloured tag: which ARMOR domain a control belongs to.
export default function ArmorChip({ domain, title, full = false }) {
  const d = ARMOR[domain];
  if (!d) return null;
  return (
    <span className="armor-chip" style={{ "--c": d.color }} title={title || d.name}>
      {full ? d.name : d.short}
    </span>
  );
}
