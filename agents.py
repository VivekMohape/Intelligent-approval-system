from llm import call_llm
from models import Asset, Review, FinalSummary


async def marketing_coordinator(state):
    prompt = f"""
    Extract the title, description, claims and target audience from this marketing content.
    Copy each claim as it is written. Use null if no target audience is stated.

    Content:
    {state['raw_input']}
    """
    return {"asset": await call_llm(prompt, Asset)}


async def _review(state, role, focus):
    prompt = f"""
    You are the {role} reviewer for marketing content. Check {focus}.
    Decide "Approved" or "Changes Required". List the changes that must be made before
    approval, and separately any optional recommendations.

    Asset:
    {state['asset'].model_dump_json()}
    """
    return await call_llm(prompt, Review)


async def marketing_review(state):
    focus = "that the message is clear, persuasive and suited to its audience"
    return {"marketing": await _review(state, "marketing", focus)}


async def brand_review(state):
    focus = "that the tone is professional, consistent and credible"
    return {"brand": await _review(state, "brand", focus)}


async def compliance_review(state):
    focus = "for unsupported claims, guarantees and missing disclaimers"
    return {"compliance": await _review(state, "compliance", focus)}


async def summary(state):
    overall = "Approved"

    if any([
        state["marketing"].decision == "Changes Required",
        state["brand"].decision == "Changes Required",
        state["compliance"].decision == "Changes Required"
    ]):
        overall = "Changes Required"

    return {
        "final": FinalSummary(
            overall_decision=overall,
            marketing=state["marketing"],
            brand=state["brand"],
            compliance=state["compliance"]
        )
    }
