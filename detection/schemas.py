
from pydantic import BaseModel, Field, field_validator
from typing import Literal

ObjectType = Literal["person", "vehicle", "animal", "other"]


class ObservedObject(BaseModel):
    object_type: ObjectType
    activity: str = "unknown"
    zone: str = "unknown"
    description: str = ""
    bbox: list[float] | None = None
    track_id: str | None = None
    confidence: float | None = None

    @field_validator("bbox")
    @classmethod
    def validate_bbox(cls, value):
        if value is None:
            return value
        if len(value) != 4 or any(v < 0 or v > 1 for v in value):
            raise ValueError("bbox must contain four normalized values between 0 and 1")
        x1, y1, x2, y2 = value
        if x2 < x1 or y2 < y1:
            raise ValueError("bbox coordinates are invalid")
        return value


class FrameAnalysis(BaseModel):
    scene_description: str = "No clear activity observed."
    objects: list[ObservedObject] = Field(default_factory=list)
    notable_activity: str = "none"
