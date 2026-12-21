"""
high_ticket_sales_engine.py — evidence-based B2B sales draft generator.

The generator prepares reviewable call and follow-up drafts. It does not
authorize outreach, promise outcomes, set commercial terms, or issue checkout
links. The buyer's problem, economics, scope and next step must be verified
before a human approves customer-facing use.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from MBM.LeadEngine.canonical_deal_engine import CanonicalDeal, CanonicalDealMemory


VERIFIED_DECISION_ROLES = {
    "VERIFIED_OWNER", "VERIFIED_EXECUTIVE", "VERIFIED_DECISION_MAKER",
}


def _enum_value(value: Any) -> str:
    return str(getattr(value, "value", value or "")).upper()


def _first_name(deal: CanonicalDeal) -> str:
    if (
        deal.identity_verified
        and deal.contact_verified
        and deal.company_association_verified
        and _enum_value(deal.owner_status_verified) in VERIFIED_DECISION_ROLES
        and deal.owner_name.strip()
    ):
        return deal.owner_name.strip().split()[0]
    return "[verified contact name]"


def _source_backed_signal(deal: CanonicalDeal) -> bool:
    return bool(
        deal.identity_verified
        and deal.source_url.strip()
        and deal.source_date.strip()
        and deal.evidence_provenance
        and deal.why_this_deal.strip()
    )


def _evidence_gaps(deal: CanonicalDeal) -> list[str]:
    gaps: list[str] = []
    if not deal.identity_verified:
        gaps.append("Company identity is not verified.")
    if not deal.contact_verified:
        gaps.append("Contact identity is not verified.")
    if not deal.company_association_verified:
        gaps.append("Contact-to-company association is not verified.")
    if _enum_value(deal.owner_status_verified) not in VERIFIED_DECISION_ROLES:
        gaps.append("Decision-maker authority is not verified.")
    if not (deal.source_url.strip() and deal.source_date.strip() and deal.evidence_provenance):
        gaps.append("A dated source URL and evidence-provenance record are missing.")
    if not deal.why_this_deal.strip():
        gaps.append("No specific source-backed reason for relevance is recorded.")
    if not deal.primary_offer.strip():
        gaps.append("A single approved diagnostic or pilot offer is not recorded.")
    gaps.append("Buyer-confirmed problem, baseline KPI and economic impact must be established in discovery.")
    gaps.append("Scope, delivery capacity, price, terms and payment milestone require human approval.")
    return gaps


def generate_12_point_sales_blueprint(deal: CanonicalDeal) -> Dict[str, Any]:
    """Generate a source-aware sales brief whose copy is always review-only."""
    first_name = _first_name(deal)
    company = deal.company_name if deal.identity_verified else "your organization"
    vertical = deal.vertical if deal.identity_verified else "your business"
    source_backed = _source_backed_signal(deal)

    if source_backed:
        context = (
            f"Our dated notes record this public signal: {deal.why_this_deal.strip()} "
            f"(observed {deal.source_date}). I may be missing context, so I wanted "
            "to ask whether it is still relevant."
        )
    else:
        context = (
            "I do not have a verified, current business signal to reference yet, "
            "so I do not want to assume your team has a problem."
        )

    opener = (
        f"Hi {first_name} — I'm reaching out about {company}. {context} "
        "Would you be open to a brief question about how your team currently "
        "handles this workflow? If it is not relevant, I can leave it there."
    )

    discovery = [
        "Please walk me through the current process from the initial trigger to the completed outcome.",
        "Where, if anywhere, does work wait, get re-entered, require manual checking or fall between teams?",
        "How often does that happen, who owns it, and what baseline would let us measure its impact?",
        "What systems, permissions, security requirements or approval steps would a change need to respect?",
        "Who would decide whether a small, fixed-scope pilot was worth testing?",
    ]

    value_frame = (
        "We should not estimate savings, recovered revenue or ROI before a baseline exists. "
        "First agree the current process, a measurable KPI, the data source and the sample window. "
        "Then a bounded pilot can be accepted, revised or stopped against those agreed criteria."
    )

    objections = {
        "too_busy": (
            "Understood. Would a short written summary be useful, or would you prefer that I close this out?"
        ),
        "too_expensive": (
            "That may be the right decision. We should compare the scoped cost with a buyer-verified "
            "baseline before judging the economics. If the numbers do not justify the work, we should not proceed."
        ),
        "already_have_software": (
            "That is useful context. We would first map the workflow around your current tools and only "
            "suggest an integration if there is a verified gap and the existing systems can support it."
        ),
        "send_information": (
            "Certainly. Which workflow and decision criteria should the summary address? I will send "
            "only the relevant material, subject to your preferred contact channel."
        ),
        "need_to_consult_partner": (
            "Of course. Who else should review the problem, scope and success measure? I will not assume "
            "their approval or book a follow-up unless you ask me to."
        ),
    }

    trial_close = (
        "Would it make sense to define a small diagnostic or pilot after we confirm the problem, "
        "data access, acceptance criteria, delivery dependencies and commercial terms?"
    )

    final_close = (
        "If the written scope, exclusions, success metric, dependencies and commercial terms are acceptable, "
        "the next step is a proposal for your review. Nothing starts and no payment link is issued until "
        "the authorized scope and payment milestone are approved."
    )

    followup_sms = (
        "[DRAFT ONLY — use only when this channel is authorized and follow-up is requested] "
        f"Hi {first_name}, thank you for the conversation. My notes say the problem to examine is "
        "[buyer-confirmed problem], and the next step is [agreed action] by [agreed date]. "
        "Please correct anything I have misunderstood. Reply STOP or tell me if you do not want further messages."
    )

    followup_email = {
        "subject": f"Draft follow-up: [confirmed workflow] — {company}",
        "body": (
            f"Hi {first_name},\n\n"
            "Thank you for speaking with me. I have recorded the following for your review:\n\n"
            "- Current workflow: [buyer-confirmed description]\n"
            "- Problem / impact: [buyer-stated issue and evidence]\n"
            "- Baseline KPI: [metric, source and measurement window]\n"
            "- Agreed next step: [action, owner and date]\n\n"
            "These notes are a draft; please correct anything that is inaccurate. "
            "No implementation scope, price, timeline or result has been agreed unless it is "
            "separately confirmed in writing.\n\n"
            "Best regards,\n[approved sender name and contact details]\n"
        ),
    }

    blueprint = {
        "1_why_this_lead": (
            deal.why_this_deal.strip() if source_backed
            else "Not established — obtain a dated, source-backed business signal."
        ),
        "2_decision_maker": (
            deal.owner_name if _first_name(deal) != "[verified contact name]"
            else "Not verified — confirm role and authority."
        ),
        "3_company": company,
        "4_vertical": vertical,
        "5_pain_point": (
            "Discovery hypothesis only — validate with the buyer; do not present as fact."
        ),
        "6_primary_offer": (
            deal.primary_offer.strip() if deal.primary_offer.strip()
            else "Not set — agree one narrow diagnostic before pitching."
        ),
        "7_opener": opener,
        "8_discovery_questions": discovery,
        "9_value_frame": value_frame,
        "10_objection_matrix": objections,
        "11_trial_close": trial_close,
        "12_final_close": final_close,
        "followup_sms": followup_sms,
        "followup_email": followup_email,
        "evidence_gaps": _evidence_gaps(deal),
        "source_backed_signal": source_backed,
        "requires_human_review": True,
        "send_authorized": False,
        "payment_link_included": False,
        "deployment_timeline_promised": False,
        "roi_or_guarantee_claimed": False,
    }
    return blueprint


def enrich_memory_with_sales_blueprints():
    """Store safe, review-only drafts in the existing canonical deal memory."""
    memory = CanonicalDealMemory()
    print(
        f"\n[SALES ENGINE] Preparing review-only sales drafts for "
        f"{len(memory.deals)} deals..."
    )

    for deal in memory.deals.values():
        blueprint = generate_12_point_sales_blueprint(deal)
        deal.sales_script = blueprint["7_opener"]
        deal.objection_handling = blueprint["10_objection_matrix"]
        # Do not overwrite the recorded deal thesis with an unmeasured ROI claim.
        if not deal.economic_thesis.strip():
            deal.economic_thesis = blueprint["9_value_frame"]

    memory.save()
    print(f"  Saved review-only drafts to Canonical Deal Memory: {memory.storage_path}")


if __name__ == "__main__":
    enrich_memory_with_sales_blueprints()
