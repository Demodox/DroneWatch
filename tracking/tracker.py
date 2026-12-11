
from dataclasses import dataclass, field
from detection.schemas import ObservedObject


@dataclass
class Track:
    track_id: str
    object_type: str
    first_seen: float
    last_seen: float
    current_zone: str
    observation_count: int = 1
    activities: list[str] = field(default_factory=list)
    zones: list[str] = field(default_factory=list)
    description: str = ""
    bbox: list[float] | None = None


class ContextTracker:
    """Maintain temporal history using IDs supplied by ByteTrack."""

    def __init__(self, run_prefix: str = "run"):
        self.run_prefix = run_prefix
        self.tracks: dict[str, Track] = {}
        self._next_untracked_id = 1

    def update(
        self,
        timestamp: float,
        objects: list[ObservedObject]
    ) -> list[Track]:

        updated = []

        for obj in objects:

            if obj.track_id is not None:
                track_id = f"{self.run_prefix}_track_{obj.track_id}"
            else:
                # Fallback for detections without a ByteTrack ID.
                track_id = (
                    f"{self.run_prefix}_untracked_"
                    f"{self._next_untracked_id}"
                )
                self._next_untracked_id += 1

            track = self.tracks.get(track_id)

            if track is None:
                track = Track(
                    track_id=track_id,
                    object_type=obj.object_type,
                    first_seen=timestamp,
                    last_seen=timestamp,
                    current_zone=obj.zone,
                    observation_count=1,
                    activities=[obj.activity],
                    zones=[obj.zone],
                    description=obj.description,
                    bbox=obj.bbox,
                )
                self.tracks[track_id] = track

            else:
                track.last_seen = timestamp
                track.current_zone = obj.zone
                track.observation_count += 1
                track.description = obj.description
                track.bbox = obj.bbox

                if not track.activities or track.activities[-1] != obj.activity:
                    track.activities.append(obj.activity)

                if obj.zone not in track.zones:
                    track.zones.append(obj.zone)

            updated.append(track)

        return updated
