"""Runs the 10 sample questions, saves the results and reports two scores."""

import json
import time
from pathlib import Path

from config import MODEL_NAME
from main import answer_question, ensure_database
from retriever import retrieve_chunks

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "sample_inputs" / "questions.json"
OUTPUT_FILE = BASE_DIR / "sample_outputs" / "results.json"
DELAY_SECONDS = 3
ATTEMPTS = 3
RETRY_SECONDS = 30


def ask_with_retry(question):
    """Ask a question, trying again if the Gemini call fails."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return answer_question(question)
        except Exception as error:
            if attempt == ATTEMPTS:
                raise
            print(f"     Attempt {attempt} failed, retrying: {str(error)[:80]}")
            time.sleep(RETRY_SECONDS)


def run_question(sample):
    """Answer one sample question and check it against what was expected."""
    result = dict(sample)

    # Retrieval is local, so score it even if Gemini fails later.
    chunks = retrieve_chunks(sample["question"])
    expected = sample["expected_source"]
    result["retrieved_chunks"] = [
        {"source": c["source"], "distance": round(c["distance"], 3)} for c in chunks
    ]
    result["right_file_first"] = (
        bool(chunks) and chunks[0]["source"] == expected if expected else None
    )

    try:
        response = ask_with_retry(sample["question"])
    except Exception as error:
        result.update(error=str(error), correct=False)
        return result

    if expected:
        correct = not response["refused"] and expected in response["answer"]
    else:
        correct = response["refused"]

    result.update(
        answer=response["answer"], refused=response["refused"], correct=correct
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
        "failed_gemini_calls": sum("error" in r for r in results),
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
    print(f"Failed Gemini calls: {summary['failed_gemini_calls']}")


if __name__ == "__main__":
    main()
