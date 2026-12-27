import json
import time
from pathlib import Path

from classifier import ClassificationError, classify_complaint

BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "sample_inputs" / "complaints.json"
OUTPUT_PATH = BASE_DIR / "sample_outputs" / "results.json"


def main():
    samples = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    results = []
    category_matches = 0
    priority_matches = 0

    for index, sample in enumerate(samples):
        if index > 0:
            time.sleep(3)

        entry = {
            "complaint": sample["complaint"],
            "expected_category": sample["expected_category"],
            "expected_priority": sample["expected_priority"],
        }
        try:
            result = classify_complaint(sample["complaint"])
            entry.update(
                category=result.category,
                priority=result.priority,
                reason=result.reason,
                category_match=result.category == sample["expected_category"],
                priority_match=result.priority == sample["expected_priority"],
            )
        except ClassificationError as exc:
            entry.update(error=str(exc), category_match=False, priority_match=False)

        category_matches += entry["category_match"]
        priority_matches += entry["priority_match"]
        results.append(entry)
        print(
            f"{index + 1}. {sample['complaint']} -> "
            f"{entry.get('category', 'ERROR')}/{entry.get('priority', 'ERROR')} "
            f"(expected {sample['expected_category']}/{sample['expected_priority']})"
        )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(results, indent=4), encoding="utf-8")

    total = len(samples)
    print(f"\n{category_matches}/{total} categories matched")
    print(f"{priority_matches}/{total} priorities matched")


if __name__ == "__main__":
    main()
