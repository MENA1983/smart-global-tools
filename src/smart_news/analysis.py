"""Deterministic first-pass financial news triage.

This module labels topics and editorial urgency. It does not predict prices,
infer trade direction, or replace source verification and human review.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TopicRule:
    topic: str
    markets: tuple[str, ...]
    keywords: tuple[str, ...]
    urgency: int


RULES = (
    TopicRule("central_bank_policy", ("macro", "forex", "bonds", "gold"), (
        "interest rate", "rate decision", "monetary policy", "federal reserve",
        "fomc", "ecb", "central bank", "policy statement", "rate hike", "rate cut",
        "سعر الفائدة", "أسعار الفائدة", "قرار الفائدة", "السياسة النقدية", "البنك المركزي",
        "الاحتياطي الفيدرالي", "الفيدرالي", "المركزي الأوروبي", "رفع الفائدة", "خفض الفائدة",
    ), 5),
    TopicRule("inflation", ("macro", "forex", "bonds", "gold"), (
        "inflation", "consumer price", "cpi", "producer price", "ppi", "التضخم",
        "مؤشر أسعار المستهلك", "أسعار المستهلك", "مؤشر أسعار المنتجين",
    ), 5),
    TopicRule("employment", ("macro", "forex", "bonds"), (
        "employment", "nonfarm payroll", "payrolls", "unemployment", "jobless claims",
        "البطالة", "معدل البطالة", "الوظائف", "الرواتب", "سوق العمل",
    ), 4),
    TopicRule("economic_growth", ("macro", "equities", "forex"), (
        "gross domestic product", "gdp", "economic growth", "recession",
        "الناتج المحلي", "النمو الاقتصادي", "الركود الاقتصادي",
    ), 4),
    TopicRule("regulatory", ("equities", "crypto", "other"), (
        "securities and exchange commission", "regulatory", "enforcement", "lawsuit",
        "settlement", "approval", "investigation", "الرقابة المالية",
        "الهيئة العامة للرقابة المالية", "تنظيم السوق", "تحقيق", "غرامة", "موافقة",
    ), 4),
    TopicRule("energy", ("energy", "commodities"), (
        "crude oil", "oil prices", "opec", "natural gas", "energy supply", "petroleum",
        "eia", "النفط", "البترول", "الغاز الطبيعي", "أوبك", "إمدادات الطاقة",
    ), 3),
    TopicRule("geopolitical", ("macro", "energy", "gold", "commodities"), (
        "sanctions", "geopolitical", "military conflict", "trade restrictions", "tariffs",
        "shipping disruption", "عقوبات", "توترات جيوسياسية", "نزاع عسكري",
        "قيود تجارية", "رسوم جمركية", "تعطل الشحن",
    ), 5),
    TopicRule("corporate", ("equities",), (
        "earnings", "quarterly results", "merger", "acquisition", "dividend", "guidance",
        "share buyback", "الأرباح", "نتائج الأعمال", "اندماج", "استحواذ", "توزيعات الأرباح",
    ), 3),
)

URGENT_TERMS = (
    "emergency", "unscheduled", "suspends trading", "bank failure", "default",
    "market closure", "emergency meeting", "قرار طارئ", "اجتماع طارئ",
    "تعليق التداول", "إفلاس بنك",
)


def analyze_event(event: dict) -> dict:
    """Return transparent triage annotation linked to the input event ID."""
    if not isinstance(event, dict) or not isinstance(event.get("event_id"), str) or not event["event_id"].strip():
        raise ValueError("event must include a non-empty event_id")
    title = event.get("title") if isinstance(event.get("title"), str) else ""
    summary = event.get("summary") if isinstance(event.get("summary"), str) else ""
    text = f"{title} {summary}".casefold()
    raw_markets = event.get("markets", [])
    source_markets = [m for m in raw_markets if isinstance(m, str)] if isinstance(raw_markets, list) else []

    matched: list[TopicRule] = []
    evidence: list[str] = []
    for rule in RULES:
        terms = [term for term in rule.keywords if term in text]
        if terms:
            matched.append(rule)
            evidence.extend(terms)

    if not matched:
        return {
            "event_id": event["event_id"], "analysis_version": "rules-1.1",
            "topics": ["unclassified"], "markets": sorted(set(source_markets)),
            "editorial_priority": 1, "priority_label": "low", "matched_terms": [],
            "verification_status": event.get("verification_status", "pending"),
            "limitations": ["keyword triage only", "not independently verified", "not a price forecast"],
        }

    priority = max(rule.urgency for rule in matched)
    if any(term in text for term in URGENT_TERMS):
        priority = 5
    label = "high" if priority >= 5 else "medium" if priority >= 3 else "low"
    inferred_markets = {market for rule in matched for market in rule.markets}
    return {
        "event_id": event["event_id"], "analysis_version": "rules-1.1",
        "topics": sorted({rule.topic for rule in matched}),
        "markets": sorted(set(source_markets) | inferred_markets),
        "editorial_priority": priority, "priority_label": label,
        "matched_terms": sorted(set(evidence)),
        "verification_status": event.get("verification_status", "pending"),
        "limitations": [
            "keyword triage only",
            "priority is editorial urgency, not expected market impact",
            "not independently verified",
            "not a price forecast or trading signal",
        ],
    }
