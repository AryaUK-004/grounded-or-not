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

if __name__ == "__main__":
    unittest.main()
