"""A small deterministic lexical checker for answer claims."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

_STOPWORDS = set("a an and are as at be been being by can could did do does for from has have if in into is it may of on or our shall should that the their then there these this those to was were will with would".split())
_NEGATION = re.compile(r"\b(?:not|no|never|cannot|can't|won't|isn't|aren't|don't|doesn't|didn't|without)\b", re.IGNORECASE)

def is_negated(text: str) -> bool:
    """Recognize common explicit negation words; this is intentionally simple."""
    # "Not only" does not negate the claim that follows.
    text = re.sub(r"\bnot\s+only\b", "", text, flags=re.IGNORECASE)
    return bool(_NEGATION.search(text))

def split_sentences(text: str) -> list[str]:
    """Split at common sentence punctuation or line breaks."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if part.strip()]

def keywords(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in _STOPWORDS and len(word) > 1}

def check(reference: str, answer: str) -> list[dict[str, object]]:
    """Return one lexical verdict per answer sentence, with its best evidence."""
    indexed = [(sentence, keywords(sentence)) for sentence in split_sentences(reference)]
    results = []
    for claim in split_sentences(answer):
        claim_words = keywords(claim)
        if not claim_words:
            results.append({"claim": claim, "verdict": "uncertain", "score": 0.0, "evidence": None, "overlap": []})
            continue
        best_sentence, best_overlap, best_score = None, set(), 0.0
        claim_negated = is_negated(claim)
        for sentence, sentence_words in indexed:
            overlap = claim_words & sentence_words
            score = len(overlap) / len(claim_words)
            if score > best_score:
                best_sentence, best_overlap, best_score = sentence, overlap, score
        contradicts = (
            best_sentence is not None
            and best_score >= 0.35
            and claim_negated != is_negated(best_sentence)
        )
        verdict = "contradicts" if contradicts else "supported" if best_score >= 0.7 else "uncertain" if best_score >= 0.35 else "unsupported"
        results.append({"claim": claim, "verdict": verdict, "score": round(best_score, 2), "evidence": best_sentence, "overlap": sorted(best_overlap)})
    return results

def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--reference", help="Reference text")
    source.add_argument("--reference-file", type=Path, help="UTF-8 reference file")
    answer = parser.add_mutually_exclusive_group(required=True)
    answer.add_argument("--answer", help="Answer text")
    answer.add_argument("--answer-file", type=Path, help="UTF-8 answer file")
    args = parser.parse_args()
    reference = args.reference if args.reference is not None else args.reference_file.read_text(encoding="utf-8")
    response = args.answer if args.answer is not None else args.answer_file.read_text(encoding="utf-8")
    print(json.dumps(check(reference, response), indent=2))

if __name__ == "__main__":
    main()
