from dataclasses import dataclass
from pathlib import Path
import cv2

@dataclass
class VideoFrame:
    frame_number: int
    timestamp_seconds: float
    image_path: str


def extract_frames(video_path: str | Path, output_dir: str | Path, interval_seconds: int = 2,
                   max_width: int = 1280, max_frames: int = 300) -> tuple[list[VideoFrame], float]:
    """Extract one frame every interval_seconds. Returns frames and source duration."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError("Could not open this video. Try MP4, AVI, or MOV.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    duration = frame_count / fps if fps else 0.0
    step = max(1, int(round(fps * interval_seconds)))
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[VideoFrame] = []
    frame_index = 0
    saved_index = 0

    try:
        while saved_index < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % step == 0:
                height, width = frame.shape[:2]
                if width > max_width:
                    new_height = int(height * max_width / width)
                    frame = cv2.resize(frame, (max_width, new_height), interpolation=cv2.INTER_AREA)
                timestamp = frame_index / fps
                path = output_dir / f"frame_{saved_index:05d}_{timestamp:.2f}.jpg"
                if not cv2.imwrite(str(path), frame, [cv2.IMWRITE_JPEG_QUALITY, 85]):
                    raise RuntimeError(f"Could not write extracted frame: {path}")
                extracted.append(VideoFrame(saved_index, timestamp, str(path)))
                saved_index += 1
            frame_index += 1
    finally:
        cap.release()

    if not extracted:
        raise ValueError("No frames could be extracted from this video.")
    return extracted, duration
