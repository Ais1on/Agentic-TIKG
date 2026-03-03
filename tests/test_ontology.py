from agentic_tikg.models import EntityType, RelationshipType
from agentic_tikg.models.ontology import is_relation_allowed


def test_allowed_relation() -> None:
    assert is_relation_allowed(
        EntityType.THREAT_ACTOR,
        RelationshipType.EXPLOITS,
        EntityType.VULNERABILITY,
    )


def test_disallowed_relation() -> None:
    assert not is_relation_allowed(
        EntityType.VULNERABILITY,
        RelationshipType.EXPLOITS,
        EntityType.THREAT_ACTOR,
    )
