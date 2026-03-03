from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class EntityType(str, Enum):
    THREAT_ACTOR = "ThreatActor"
    MALWARE = "Malware"
    TOOL = "Tool"
    VULNERABILITY = "Vulnerability"
    INDICATOR = "Indicator"
    ATTACK_PATTERN = "AttackPattern"
    CAMPAIGN = "Campaign"
    INFRASTRUCTURE = "Infrastructure"
    IDENTITY = "Identity"
    LOCATION = "Location"
    REPORT = "Report"


class RelationshipType(str, Enum):
    USES = "uses"
    TARGETS = "targets"
    EXPLOITS = "exploits"
    INDICATES = "indicates"
    ATTRIBUTED_TO = "attributed-to"
    COMMUNICATES_WITH = "communicates-with"
    DELIVERS = "delivers"
    MITIGATES = "mitigates"
    RELATED_TO = "related-to"


ALLOWED_RELATION_RULES: set[tuple[EntityType, RelationshipType, EntityType]] = {
    (EntityType.THREAT_ACTOR, RelationshipType.USES, EntityType.MALWARE),
    (EntityType.THREAT_ACTOR, RelationshipType.USES, EntityType.TOOL),
    (EntityType.THREAT_ACTOR, RelationshipType.TARGETS, EntityType.IDENTITY),
    (EntityType.THREAT_ACTOR, RelationshipType.TARGETS, EntityType.LOCATION),
    (EntityType.THREAT_ACTOR, RelationshipType.EXPLOITS, EntityType.VULNERABILITY),
    (EntityType.MALWARE, RelationshipType.TARGETS, EntityType.IDENTITY),
    (EntityType.MALWARE, RelationshipType.COMMUNICATES_WITH, EntityType.INFRASTRUCTURE),
    (EntityType.INDICATOR, RelationshipType.INDICATES, EntityType.MALWARE),
    (EntityType.INDICATOR, RelationshipType.INDICATES, EntityType.THREAT_ACTOR),
    (EntityType.CAMPAIGN, RelationshipType.ATTRIBUTED_TO, EntityType.THREAT_ACTOR),
    (EntityType.TOOL, RelationshipType.RELATED_TO, EntityType.ATTACK_PATTERN),
    (EntityType.MALWARE, RelationshipType.RELATED_TO, EntityType.ATTACK_PATTERN),
}


class STIXEntity(BaseModel):
    id: str = Field(..., description="Unique entity id in current subgraph")
    type: EntityType
    name: str = Field(..., min_length=1)
    aliases: list[str] = Field(default_factory=list)
    description: str = ""
    confidence: float = Field(default=0.7, ge=0, le=1)
    external_references: list[str] = Field(default_factory=list)


class STIXRelationship(BaseModel):
    source_id: str
    source_type: EntityType
    relation_type: RelationshipType
    target_id: str
    target_type: EntityType
    source_evidence: str = Field(..., min_length=1)
    confidence: float = Field(default=0.7, ge=0, le=1)

    @field_validator("source_evidence")
    @classmethod
    def ensure_evidence_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("source_evidence cannot be blank")
        return value


class GraphSubgraph(BaseModel):
    entities: list[STIXEntity] = Field(default_factory=list)
    relationships: list[STIXRelationship] = Field(default_factory=list)
    extraction_notes: str = ""


class VerificationError(BaseModel):
    level: Literal["error", "warning"] = "error"
    code: str
    message: str


class VerificationReport(BaseModel):
    is_valid: bool
    errors: list[VerificationError] = Field(default_factory=list)


def is_relation_allowed(
    source_type: EntityType,
    relation_type: RelationshipType,
    target_type: EntityType,
) -> bool:
    return (source_type, relation_type, target_type) in ALLOWED_RELATION_RULES
