# DroneWatch Architecture

## Data flow

Video upload -> OpenCV frame extraction -> Groq vision analysis -> Pydantic validation -> context tracker -> deterministic security rules -> SQLite -> Streamlit dashboard.

## Design decisions

- **OpenCV:** decode common video formats and sample frames without loading the complete video into memory.
- **Groq + Qwen vision:** image understanding and concise structured scene observations. Model ID is configurable through `GROQ_MODEL`.
- **Pydantic:** reject malformed model responses before they can affect tracking or alerts.
- **Python rules:** determine alert type and severity using configured zones, time windows, and duration. The LLM does not decide alert severity.
- **SQLite:** simple persistent storage for a single-instance prototype. Indexes support common timeline and track queries.
- **Streamlit:** fast operator-facing demo without maintaining a separate frontend and API service.

## Context model

Each track stores first/last observation times, object type, current and previous zones, activities, and observation count. Frame observations are associated using approximate normalized bounding-box centers, with a short-gap fallback when boxes are unavailable.

## Limitations

The vision model may miss objects or return approximate boxes. The simple association algorithm can split or merge identities and is not a production multi-object tracker. Production deployment should use a dedicated detector and ByteTrack, explicit camera/drone calibration, access-control integration, event review, and a human-in-the-loop response process.

## Scaling path

For multiple drones or concurrent uploads: move video/frame assets to object storage, use PostgreSQL for shared state, queue video jobs, run independent inference workers, and separate the dashboard from processing services. Preserve event timestamps and track IDs across worker boundaries.
