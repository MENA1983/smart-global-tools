import unittest

from smart_news.analysis import analyze_event


class NewsAnalysisTests(unittest.TestCase):
    def test_central_bank_event_gets_high_editorial_priority(self):
        result = analyze_event({
            "event_id": "event-1", "title": "Federal Reserve rate decision",
            "summary": "The central bank announced its monetary policy statement.",
            "markets": ["macro"], "verification_status": "pending",
        })
        self.assertIn("central_bank_policy", result["topics"])
        self.assertEqual(result["priority_label"], "high")
        self.assertIn("not a price forecast or trading signal", result["limitations"])

    def test_keyword_triage_does_not_infer_affected_markets(self):
        result = analyze_event({
            "event_id": "event-market-1", "title": "CPI inflation release",
            "summary": "Consumer price index update.",
            "markets": ["other"], "verification_status": "pending",
        })
        self.assertIn("inflation", result["topics"])
        self.assertEqual(result["markets"], ["other"])
        self.assertIn("not a price forecast", " ".join(result["limitations"]))

    def test_unknown_topic_is_not_guessed(self):
        result = analyze_event({
            "event_id": "event-2", "title": "Community art festival",
            "summary": "A local event this weekend.", "markets": ["other"],
        })
        self.assertEqual(result["topics"], ["unclassified"])
        self.assertEqual(result["editorial_priority"], 1)

    def test_multiple_topics_are_preserved(self):
        result = analyze_event({
            "event_id": "event-3", "title": "Oil supply disruption after new sanctions",
            "summary": "Shipping disruption affects crude oil supply.", "markets": ["energy"],
        })
        self.assertIn("energy", result["topics"])
        self.assertIn("geopolitical", result["topics"])
        self.assertEqual(result["priority_label"], "high")

    def test_arabic_inflation_headline_is_classified(self):
        result = analyze_event({
            "event_id": "event-ar-1", "title": "بيان صحفي بشأن التضخم ومؤشر أسعار المستهلك",
            "summary": "أعلن البنك المركزي بيانات التضخم الشهرية.",
            "markets": ["macro"], "verification_status": "pending",
        })
        self.assertIn("inflation", result["topics"])
        self.assertIn("central_bank_policy", result["topics"])
        self.assertEqual(result["priority_label"], "high")

    def test_malformed_market_values_do_not_crash(self):
        result = analyze_event({"event_id": "event-5", "title": "CPI inflation", "markets": [{"bad": True}]})
        self.assertIn("inflation", result["topics"])

    def test_missing_or_blank_event_id_is_rejected(self):
        for event in ({}, {"event_id": ""}, {"event_id": None}):
            with self.subTest(event=event), self.assertRaises(ValueError):
                analyze_event(event)

    def test_analysis_never_changes_verification_state(self):
        result = analyze_event({
            "event_id": "event-4", "title": "CPI inflation data",
            "summary": "Consumer price index release.", "markets": ["macro"],
            "verification_status": "pending",
        })
        self.assertEqual(result["verification_status"], "pending")


if __name__ == "__main__":
    unittest.main()
