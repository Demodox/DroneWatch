from detection.schemas import ObservedObject
from tracking.tracker import ContextTracker


def test_same_object_is_associated_across_nearby_frames():
    tracker = ContextTracker()

    first = ObservedObject(
        object_type="person",
        zone="main_gate",
        bbox=[.1, .1, .2, .3],
        track_id="1",
    )

    second = ObservedObject(
        object_type="person",
        zone="main_gate",
        bbox=[.11, .1, .21, .3],
        track_id="1",
    )

    t1 = tracker.update(0, [first])[0]
    t2 = tracker.update(2, [second])[0]

    assert t1.track_id == t2.track_id
    assert t2.observation_count == 2
    assert t2.first_seen == 0
    assert t2.last_seen == 2


def test_empty_frame_does_not_create_track():
    tracker = ContextTracker()
    assert tracker.update(0, []) == []
    assert tracker.tracks == {}
