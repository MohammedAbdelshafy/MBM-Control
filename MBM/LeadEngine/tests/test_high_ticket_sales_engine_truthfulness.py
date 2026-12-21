"""Truthfulness and approval tests for the high-ticket sales draft generator."""
import json
import unittest

from MBM.LeadEngine.canonical_deal_engine import (
    CanonicalDeal,
    DealType,
    OwnerStatus,
    SourceClass,
)
from MBM.LeadEngine.high_ticket_sales_engine import generate_12_point_sales_blueprint


def make_deal(**overrides):
    values = {
        "id": "deal-1",
        "deal_type": DealType.BUSINESS_AI,
        "lead_id": "lead-1",
        "source": "company website",
        "source_class": SourceClass.COMPANY_WEBSITE,
        "company_name": "Example Operations Ltd",
        "vertical": "logistics",
        "primary_offer": "",
    }
    values.update(overrides)
    return CanonicalDeal(**values)


class TestHighTicketSalesDraftTruthfulness(unittest.TestCase):
    def test_default_blueprint_is_review_only_and_has_evidence_gaps(self):
        blueprint = generate_12_point_sales_blueprint(make_deal())
        self.assertFalse(blueprint["send_authorized"])
        self.assertTrue(blueprint["requires_human_review"])
        self.assertFalse(blueprint["payment_link_included"])
        self.assertFalse(blueprint["deployment_timeline_promised"])
        self.assertFalse(blueprint["roi_or_guarantee_claimed"])
        self.assertFalse(blueprint["source_backed_signal"])
        self.assertTrue(blueprint["evidence_gaps"])
        self.assertIn("your organization", blueprint["7_opener"])

    def test_unverified_name_and_company_are_not_used_as_verified_identity(self):
        blueprint = generate_12_point_sales_blueprint(
            make_deal(owner_name="Fake Owner", identity_verified=False,
                      contact_verified=False, company_association_verified=False)
        )
        self.assertIn("[verified contact name]", blueprint["7_opener"])
        self.assertIn("your organization", blueprint["7_opener"])
        self.assertNotIn("Fake Owner", json.dumps(blueprint))

    def test_source_backed_signal_requires_identity_and_dated_provenance(self):
        deal = make_deal(
            identity_verified=True,
            source_url="https://example.com/about",
            source_date="2026-12-01",
            evidence_provenance=[{"source": "company website"}],
            why_this_deal="Company published a dated operations automation role.",
        )
        blueprint = generate_12_point_sales_blueprint(deal)
        self.assertTrue(blueprint["source_backed_signal"])
        self.assertIn("2026-12-01", blueprint["7_opener"])
        self.assertIn("operations automation role", blueprint["1_why_this_lead"])

    def test_verified_decision_maker_name_can_be_used_but_still_requires_review(self):
        deal = make_deal(
            identity_verified=True,
            contact_verified=True,
            company_association_verified=True,
            owner_status_verified=OwnerStatus.VERIFIED_EXECUTIVE,
            owner_name="Sam Taylor",
        )
        blueprint = generate_12_point_sales_blueprint(deal)
        self.assertIn("Hi Sam", blueprint["7_opener"])
        self.assertFalse(blueprint["send_authorized"])

    def test_no_unverified_roi_guarantee_timeline_or_checkout_claim(self):
        blueprint = generate_12_point_sales_blueprint(make_deal())
        copy = json.dumps(blueprint).lower()
        for forbidden in (
            "15,000", "40,000", "guaranteed roi", "guarantees zero",
            "within 48 hours", "within the first 14 days",
            "neteller.com/pay", "live demo credentials",
        ):
            self.assertNotIn(forbidden, copy)

    def test_final_close_is_proposal_and_approval_first(self):
        blueprint = generate_12_point_sales_blueprint(make_deal())
        self.assertIn("written scope", blueprint["12_final_close"])
        self.assertIn("human", " ".join(blueprint["evidence_gaps"]).lower())
        self.assertIn("nothing starts", blueprint["12_final_close"].lower())


if __name__ == "__main__":
    unittest.main()
