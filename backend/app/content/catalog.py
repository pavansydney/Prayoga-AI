"""In-memory catalog of validated content, indexed by id."""

from app.content.challenges import CHALLENGES
from app.content.concepts import CONCEPTS
from app.content.missions import MISSIONS
from app.content.objects import OBJECTS

CONCEPT_BY_ID = {c.id: c for c in CONCEPTS}
CHALLENGE_BY_ID = {c.id: c for c in CHALLENGES}
OBJECT_BY_ID = {o.id: o for o in OBJECTS}
MISSION_BY_ID = {m.id: m for m in MISSIONS}


def validate_references() -> None:
    if len(CHALLENGE_BY_ID) != len(CHALLENGES):
        raise ValueError("Duplicate challenge ids")
    for challenge in CHALLENGES:
        if challenge.concept_id not in CONCEPT_BY_ID:
            raise ValueError(f"{challenge.id}: unknown concept")
    for concept in CONCEPTS:
        if not set(concept.related) <= CONCEPT_BY_ID.keys():
            raise ValueError(f"{concept.id}: unknown related concept")
    for obj in OBJECTS:
        if obj.challenge_id not in CHALLENGE_BY_ID or not set(obj.concept_ids) <= CONCEPT_BY_ID.keys():
            raise ValueError(f"{obj.id}: unknown challenge or concept")
    for mission in MISSIONS:
        if mission.concept_id not in CONCEPT_BY_ID:
            raise ValueError(f"{mission.id}: unknown concept")


validate_references()
