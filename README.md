# Grounded or not

A small deterministic checker that compares each answer sentence with sentences in a policy reference. It returns `supported`, `uncertain`, `unsupported`, or `contradicts`, plus a lexical score, best matching reference sentence, and overlapping words.

## Run

Requires Python 3.10+ and no third-party packages.

```powershell
python grounded_checker.py --reference "Customers may return unused items within 30 days." --answer "Customers may return unused items within 30 days."
```

For longer text, use `--reference-file path` and `--answer-file path`. Run the examples and tests with:

```powershell
python -m unittest -v
```

The hand-written cases live in `examples.json`.

## Scoring

The checker lowercases text, removes common words, and compares word sets. Each answer sentence is scored against the reference sentence covering the largest fraction of its meaningful words. Scores of 0.70 or higher are `supported`; 0.35–0.69 are `uncertain`; below 0.35 are `unsupported`. If a sentence has enough word overlap but one contains a common explicit negation (such as “not”, “never”, or “without”) and the other does not, it returns `contradicts`.

## One thing I would change

I would replace raw word overlap with a calibrated entailment check and evaluate it against labeled policy examples. The negation rule catches simple cases like “returns are allowed” versus “returns are not allowed,” but it is a basic word check and can miss more complex phrasing. The checker can still mistake shared vocabulary for support, and it does not flag omitted required facts. Treat labels as triage signals, not proof.
