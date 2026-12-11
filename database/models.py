
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Float,
    Integer,
    Text,
    ForeignKey,
    DateTime,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.database import Base


class VideoRun(Base):
    __tablename__ = "video_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    duration_seconds: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
    )

    frames: Mapped[list["FrameRecord"]] = relationship(
        back_populates="run",
        cascade="all, delete-orphan",
    )
    alerts: Mapped[list["AlertRecord"]] = relationship(
        back_populates="run",
        cascade="all, delete-orphan",
    )


class FrameRecord(Base):
    __tablename__ = "frames"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("video_runs.id"),
        index=True,
    )
    frame_number: Mapped[int] = mapped_column(Integer)
    timestamp_seconds: Mapped[float] = mapped_column(Float, index=True)
    image_path: Mapped[str] = mapped_column(String(500))
    scene_description: Mapped[str] = mapped_column(Text, default="")

    run: Mapped[VideoRun] = relationship(back_populates="frames")
    detections: Mapped[list["DetectionRecord"]] = relationship(
        back_populates="frame",
        cascade="all, delete-orphan",
    )


class TrackRecord(Base):
    __tablename__ = "tracks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("video_runs.id"),
        index=True,
    )
    track_id: Mapped[str] = mapped_column(String(40), index=True)
    object_type: Mapped[str] = mapped_column(String(30))
    first_seen: Mapped[float] = mapped_column(Float)
    last_seen: Mapped[float] = mapped_column(Float)
    current_zone: Mapped[str] = mapped_column(String(80))
    observation_count: Mapped[int] = mapped_column(Integer, default=1)
    history_json: Mapped[str] = mapped_column(Text, default="{}")


class DetectionRecord(Base):
    __tablename__ = "detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    frame_id: Mapped[int] = mapped_column(
        ForeignKey("frames.id"),
        index=True,
    )
    track_id: Mapped[str] = mapped_column(String(40), index=True)
    object_type: Mapped[str] = mapped_column(String(30))
    activity: Mapped[str] = mapped_column(String(100))
    zone: Mapped[str] = mapped_column(String(80))
    description: Mapped[str] = mapped_column(Text, default="")

    frame: Mapped[FrameRecord] = relationship(back_populates="detections")


class AlertRecord(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("video_runs.id"),
        index=True,
    )
    track_id: Mapped[str] = mapped_column(String(40), index=True)
    timestamp_seconds: Mapped[float] = mapped_column(Float, index=True)
    alert_type: Mapped[str] = mapped_column(String(80))
    severity: Mapped[str] = mapped_column(String(20), index=True)
    explanation: Mapped[str] = mapped_column(Text)
    recommendation: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="open")

    run: Mapped[VideoRun] = relationship(back_populates="alerts")


class FrameTelemetry(Base):
    __tablename__ = "frame_telemetry"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    frame_id: Mapped[int] = mapped_column(
        ForeignKey("frames.id"),
        unique=True,
        index=True,
    )
    timestamp_seconds: Mapped[float] = mapped_column(Float)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    altitude_m: Mapped[float] = mapped_column(Float)
    speed_mps: Mapped[float] = mapped_column(Float)
    heading_deg: Mapped[float] = mapped_column(Float)


Index(
    "ix_frames_run_time",
    FrameRecord.run_id,
    FrameRecord.timestamp_seconds,
)
