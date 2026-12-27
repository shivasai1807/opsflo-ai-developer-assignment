from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from config import MODEL_NAME
from models import ComplaintResult
from prompt import SYSTEM_PROMPT

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


class ClassificationError(Exception):
    """Raised when the complaint could not be classified (not the same as Unknown)."""


def classify_complaint(complaint: str) -> ComplaintResult:
    try:
        llm = ChatGoogleGenerativeAI(model=MODEL_NAME, max_retries=2)
        classifier = llm.with_structured_output(ComplaintResult, method="json_schema")
        result = classifier.invoke(
            [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=complaint)]
        )
    except Exception as exc:
        raise ClassificationError(
            f"Could not classify the complaint: {type(exc).__name__}: {exc}"
        ) from exc

    if result is None:
        raise ClassificationError("Model returned no result")
    return result
