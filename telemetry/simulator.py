from dataclasses import dataclass
from bisect import bisect_right


@dataclass
class TelemetryReading:
    timestamp_seconds: float
    latitude: float
    longitude: float
    altitude_m: float
    speed_mps: float
    heading_deg: float

    @property
    def timestamp_label(self) -> str:
        minutes = int(self.timestamp_seconds // 60)
        seconds = self.timestamp_seconds % 60
        return f"{minutes:02d}:{seconds:05.2f}"

    def to_dict(self) -> dict:
        return {
            "timestamp_seconds": self.timestamp_seconds,
            "timestamp_label": self.timestamp_label,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "altitude_m": self.altitude_m,
            "speed_mps": self.speed_mps,
            "heading_deg": self.heading_deg,
        }


class DroneTelemetrySimulator:
    """
    Generates simulated GPS telemetry for a drone
    patrolling a fixed property.

    Coordinates are synthetic demonstration values.
    """

    def __init__(self):
        # Each tuple:
        # timestamp, latitude, longitude, altitude,
        # speed, heading
        self.route = [
            (0, 21.25000, 81.63000, 30, 0.0, 0),
            (5, 21.25010, 81.63010, 32, 3.0, 45),
            (10, 21.25020, 81.63025, 35, 3.5, 60),
            (15, 21.25030, 81.63040, 38, 3.5, 60),
            (20, 21.25040, 81.63030, 35, 3.0, 135),
            (25, 21.25025, 81.63010, 32, 3.0, 225),
            (30, 21.25000, 81.63000, 30, 0.0, 270),
        ]

        self.timestamps = [point[0] for point in self.route]

    def get_reading(self, timestamp_seconds: float) -> TelemetryReading:
        """
        Get interpolated telemetry at a video timestamp.
        """

        t = max(0.0, float(timestamp_seconds))

        # Clamp timestamps outside the simulated route.
        if t <= self.timestamps[0]:
            left = right = self.route[0]

        elif t >= self.timestamps[-1]:
            left = right = self.route[-1]

        else:
            index = bisect_right(self.timestamps, t)
            left = self.route[index - 1]
            right = self.route[index]

        if left[0] == right[0]:
            values = left[1:]
        else:
            ratio = (t - left[0]) / (right[0] - left[0])

            values = [
                left[i] + ratio * (right[i] - left[i])
                for i in range(1, 6)
            ]

        latitude, longitude, altitude, speed, heading = values

        return TelemetryReading(
            timestamp_seconds=t,
            latitude=latitude,
            longitude=longitude,
            altitude_m=altitude,
            speed_mps=speed,
            heading_deg=heading,
        )

    def generate_samples(
        self,
        duration_seconds: float,
        interval_seconds: float = 1.0,
    ) -> list[TelemetryReading]:
        """Generate telemetry readings at regular intervals."""

        if interval_seconds <= 0:
            raise ValueError("interval_seconds must be positive")

        samples = []
        timestamp = 0.0

        while timestamp <= duration_seconds:
            samples.append(self.get_reading(timestamp))
            timestamp += interval_seconds

        return samples