import pytest
from pydantic import ValidationError

from models import ComplaintResult


def test_valid_result():
    result = ComplaintResult(category="Electrical", priority="High", reason="Sparking wire.")
    assert result.category == "Electrical"
    assert result.priority == "High"


def test_invalid_category_rejected():
    with pytest.raises(ValidationError):
        ComplaintResult(category="Plumbing", priority="High", reason="x")


def test_invalid_priority_rejected():
    with pytest.raises(ValidationError):
        ComplaintResult(category="Sensor", priority="Urgent", reason="x")


def test_empty_reason_rejected():
    with pytest.raises(ValidationError):
        ComplaintResult(category="Sensor", priority="Low", reason="")


def test_extra_field_rejected():
    with pytest.raises(ValidationError):
        ComplaintResult(category="Sensor", priority="Low", reason="x", extra="y")
