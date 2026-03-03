from __future__ import annotations

from pydantic import BaseModel, Field


class ExtractionPlan(BaseModel):
    report_type: str = "unknown"
    focus_entities: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)
    strategy_notes: str = ""
