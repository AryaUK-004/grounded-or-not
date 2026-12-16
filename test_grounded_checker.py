import json
import unittest
from pathlib import Path
from grounded_checker import check

class ExampleCasesTest(unittest.TestCase):
    def test_examples_have_expected_verdicts(self):
        examples = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
        for case in examples:
            with self.subTest(case=case["name"]):
                result = check(case["reference"], case["answer"])
                self.assertEqual(len(result), 1)
                self.assertEqual(result[0]["verdict"], case["expected"])

    def test_answer_sentences_are_checked_separately(self):
        result = check("Returns are accepted for 30 days.", "Returns are accepted for 30 days. We offer free delivery.")
        self.assertEqual([item["verdict"] for item in result], ["supported", "unsupported"])

    def test_opposite_negation_is_reported_as_contradiction(self):
        self.assertEqual(
            check("Returns are allowed.", "Returns are not allowed.")[0]["verdict"],
            "contradicts",
        )
        self.assertEqual(
            check("Returns are not allowed.", "Returns are allowed.")[0]["verdict"],
            "contradicts",
        )

    def test_not_only_is_not_treated_as_negation(self):
        result = check("Returns are allowed.", "Returns are not only allowed, they are encouraged.")
        self.assertNotEqual(result[0]["verdict"], "contradicts")

if __name__ == "__main__":
    unittest.main()
