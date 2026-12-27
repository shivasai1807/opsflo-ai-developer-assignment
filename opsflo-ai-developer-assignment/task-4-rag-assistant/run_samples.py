"""Runs the 10 sample questions, saves the results and reports two scores."""

import json
import time
from pathlib import Path

from config import MODEL_NAME
from main import answer_question, ensure_database

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "sample_inputs" / "questions.json"
OUTPUT_FILE = BASE_DIR / "sample_outputs" / "results.json"
DELAY_SECONDS = 3


def run_question(sample):
    """Answer one sample question and check it against what was expected."""
    result = dict(sample)
    try:
        response = answer_question(sample["question"])
    except Exception as error:
        result.update(error=str(error), correct=False)
        return result

    chunks = response["chunks"]
    top_source = chunks[0]["source"] if chunks else None

    if sample["expected_source"]:
        right_file_first = top_source == sample["expected_source"]
        correct = not response["refused"] and (
            sample["expected_source"] in response["answer"]
        )
    else:
        right_file_first = None
        correct = response["refused"]

    result.update(
        answer=response["answer"],
        refused=response["refused"],
        retrieved_chunks=[
            {"source": c["source"], "distance": round(c["distance"], 3)}
            for c in chunks
        ],
        right_file_first=right_file_first,
        correct=correct,
    )
    return result


def main():
    ensure_database()
    samples = json.loads(INPUT_FILE.read_text(encoding="utf-8"))

    results = []
    for number, sample in enumerate(samples):
        if number:
            time.sleep(DELAY_SECONDS)
        result = run_question(sample)
        results.append(result)
        status = "OK  " if result["correct"] else "FAIL"
        print(f"{status} {sample['question']}")

    covered = [s for s in samples if s["expected_source"]]
    summary = {
        "model": MODEL_NAME,
        "right_file_first": (
            f"{sum(bool(r.get('right_file_first')) for r in results)}/{len(covered)}"
        ),
        "correctly_answered_or_refused": (
            f"{sum(r['correct'] for r in results)}/{len(results)}"
        ),
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(
            {"summary": summary, "results": results}, indent=2, ensure_ascii=False
        ),
        encoding="utf-8",
    )

    print(f"\nRight file first: {summary['right_file_first']}")
    print(
        "Correctly answered or refused: "
        f"{summary['correctly_answered_or_refused']}"
    )


if __name__ == "__main__":
    main()
