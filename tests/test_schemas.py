import pytest
from pydantic import ValidationError
from detection.schemas import FrameAnalysis

def test_valid_empty_frame():
    result = FrameAnalysis.model_validate({"scene_description": "Empty driveway", "objects": []})
    assert result.objects == []

def test_invalid_bbox_is_rejected():
    with pytest.raises(ValidationError):
        FrameAnalysis.model_validate({"objects": [{"object_type": "person", "bbox": [0, 0, 2, 1]}]})
