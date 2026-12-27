from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ComplaintResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Literal["Electrical", "Mechanical", "Sensor", "Unknown"]
    priority: Literal["Low", "Medium", "High"]
    reason: str = Field(min_length=1)
