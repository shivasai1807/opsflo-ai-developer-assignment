import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from classifier import ClassificationError, classify_complaint
from database import create_table, save_complaint

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


def main():
    create_table()

    complaint = input("Enter maintenance complaint: ").strip()
    if not complaint:
        print("Error: complaint cannot be empty.")
        sys.exit(1)

    try:
        result = classify_complaint(complaint)
    except ClassificationError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    output = {
        "complaint": complaint,
        "category": result.category,
        "priority": result.priority,
        "reason": result.reason,
    }
    print(json.dumps(output, indent=4))

    record_id = save_complaint(complaint, result)
    print(f"Saved with ID: {record_id}")


if __name__ == "__main__":
    main()
