"""ARMOR scorecard, agent/tool inventory and the red-team runner (Governance roles only)."""
from fastapi import APIRouter, Depends, HTTPException

from app import armor, inventory, redteam
from app.gateway import events
from app.gateway.tool_gateway import GOVERNANCE_ROLES, discover_tools
from app.identity import current_employee, require_role

router = APIRouter(prefix="/gateway", tags=["armor"])


@router.get("/armor")
def armor_scorecard(employee: dict = Depends(current_employee)):
    require_role(employee, *GOVERNANCE_ROLES)
    live = events.armor_counts()
    latest = redteam.latest()
    ctl = armor.controls_by_domain()
    domains = []
    for did, d in armor.ARMOR_DOMAINS.items():
        rt = latest["by_domain"][did] if latest else None
        domains.append({
            "id": did, **d, "coverage_label": armor.COVERAGE_LABELS[d["coverage"]],
            "controls": ctl[did], "live": live[did], "redteam": rt,
        })
    return {
        "framework": "ARMOR: AI Readiness Model for Operational Resilience",
        "domains": domains,
        "latest_redteam": latest,
        "tests_total": len(redteam.TESTS),
    }


@router.get("/inventory")
async def agent_tool_inventory(employee: dict = Depends(current_employee)):
    require_role(employee, *GOVERNANCE_ROLES)
    return inventory.build(await discover_tools())


@router.post("/redteam")
async def run_redteam(employee: dict = Depends(current_employee)):
    require_role(employee, *GOVERNANCE_ROLES)
    try:
        return await redteam.run(employee["username"])
    except redteam.NotReady as e:
        raise HTTPException(409, str(e))


@router.get("/redteam/latest")
def latest_redteam(employee: dict = Depends(current_employee)):
    require_role(employee, *GOVERNANCE_ROLES)
    return {"latest": redteam.latest()}
