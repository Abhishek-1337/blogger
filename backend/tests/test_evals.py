import unittest

from evals import evaluators
from evals.dataset import CASES, get_case
from evals.run_eval import _means, upload_langsmith


class DatasetTest(unittest.TestCase):
    def test_cases_have_frozen_inputs(self):
        self.assertGreaterEqual(len(CASES), 100)
        categories = {c["category"] for c in CASES}
        self.assertGreaterEqual(len(categories), 6)
        ids = [c["id"] for c in CASES]
        self.assertEqual(len(ids), len(set(ids)))
        for case in CASES:
            self.assertGreaterEqual(len(case["search_results"]), 6, case["id"])
            urls = [r["url"] for r in case["search_results"]]
            self.assertEqual(len(urls), len(set(urls)), case["id"])
            for r in case["search_results"]:
                self.assertTrue(r["title"] and r["url"] and len(r["snippet"]) >= 80, case["id"])
            self.assertIn("Key points:", case["research_brief"], case["id"])
            self.assertEqual(get_case(case["id"])["query"], case["query"])


class EvaluatorsTest(unittest.TestCase):
    def test_research_scores_penalize_dupes_and_thin_snippets(self):
        good = get_case("sourdough-beginner")["search_results"]
        bad = [good[0], good[0], {"title": "x", "url": "https://a.com/x", "snippet": "short"}]
        self.assertGreater(evaluators.score_research(good)["dedupe"],
                           evaluators.score_research(bad)["dedupe"])
        self.assertGreater(evaluators.score_research(good)["snippet_substance"],
                           evaluators.score_research(bad)["snippet_substance"])
        self.assertEqual(evaluators.score_research([])["count"], 0.0)

    def test_brief_scores_reward_grounded_sources(self):
        case = get_case("ev-vs-hybrid-2026")
        grounded = evaluators.score_brief(case["research_brief"], case["search_results"])
        invented = evaluators.score_brief(
            case["research_brief"].replace(
                "https://example.com/ev-hybrid-cost-2026", "https://fake.example/invented"),
            case["search_results"])
        self.assertEqual(grounded["structure"], 1.0)
        self.assertGreater(grounded["source_grounding"], invented["source_grounding"])
        self.assertEqual(evaluators.score_brief("", case["search_results"])["structure"], 0.0)

    def test_outline_scores_reward_specific_grounded_sections(self):
        case = get_case("sourdough-beginner")
        good = [{"title": "Mixing and Feeding Your First Starter",
                 "bullets": ["Combine 113g whole rye flour with 113g lukewarm water",
                             "Feed at a 1:1:1 ratio by weight every day",
                             "Keep the jar at 21-24C for steady fermentation"]} for _ in range(4)]
        bad = [{"title": "Introduction", "bullets": ["Stuff about bread"]} for _ in range(2)]
        good_scores = evaluators.score_outline(good, case["research_brief"])
        bad_scores = evaluators.score_outline(bad, case["research_brief"])
        self.assertGreater(good_scores["section_count"], bad_scores["section_count"])
        self.assertGreater(good_scores["title_specificity"], bad_scores["title_specificity"])
        self.assertGreater(good_scores["brief_coverage_proxy"], bad_scores["brief_coverage_proxy"])
        self.assertEqual(evaluators.score_outline([], case["research_brief"])["section_count"], 0.0)


class RunnerHelpersTest(unittest.TestCase):
    def test_means_aggregates_rows(self):
        rows = [{"scores": {"a": 1.0, "judge_rationale": "x"}, "mean": 1.0,
                 "usage": {"total_tokens": 10, "est_cost_usd": 0.001}},
                {"scores": {"a": 0.0}, "mean": 0.0,
                 "usage": {"total_tokens": 30, "est_cost_usd": 0.003}}]
        means = _means(rows)
        self.assertEqual(means["a"], 0.5)
        self.assertEqual(means["total_tokens"], 40)
        self.assertEqual(means["est_cost_usd"], 0.004)

    def test_langsmith_upload_skips_without_key(self):
        import os
        from unittest.mock import patch

        with patch.dict(os.environ, {}, clear=True):
            self.assertIn("skipped", upload_langsmith({"label": "x", "stage": "outline", "rows": []}, []))


if __name__ == "__main__":
    unittest.main()
