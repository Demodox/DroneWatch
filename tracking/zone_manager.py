
class ZoneManager:
    """
    Zone assignment remains unknown until property
    boundaries are calibrated against the camera view.
    """

    def get_zone(self, bbox: list[float] | None) -> str:
        return "unknown"
