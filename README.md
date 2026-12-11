# DroneWatch – AI-Powered Drone Security Analyst

A context-aware drone surveillance prototype that analyzes video, detects and tracks objects, maintains temporal context, evaluates security rules, and answers questions about analyzed videos.

Live Application: https://dronewatch.streamlit.app/

GitHub Repository: https://github.com/Demodox/DroneWatch

## 1. Features

- **Video processing:** Extracts timestamped frames using OpenCV.
- **Visual understanding:** Uses a Groq-hosted vision model to describe scenes and visible activities.
- **Object detection:** YOLO11n detects people, vehicles and selected animal classes.
- **Object tracking:** ByteTrack maintains object IDs across sampled frames.
- **Context tracking:** Maintains object observation history, timestamps and detected zones.
- **Security reasoning:** Python-based rules evaluate configured security conditions.
- **Drone telemetry:** Simulates GPS position, altitude, speed and heading synchronized with video frames.
- **Evidence storage:** SQLite stores video runs, frames, detections, tracks, telemetry and alerts.
- **Follow-up questions:** Uses stored video context and Groq to answer questions about an analyzed video.
- **Dashboard:** Streamlit provides video analysis, security alerts, object history, frame exploration and telemetry visualization.

## 2. Architecture

Video Upload → OpenCV Frame Extraction → YOLO11n Detection → ByteTrack Tracking → Context Tracking → Security Rule Evaluation → SQLite Persistence → Streamlit Dashboard

Groq vision analysis provides scene descriptions for selected frames. The latest available description is carried forward between vision-analysis calls.

The follow-up question system retrieves the selected video's stored scene descriptions, object histories and alerts before generating an answer.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core application |
| OpenCV | Video processing and frame extraction |
| YOLO11n | Object detection |
| ByteTrack | Object tracking |
| Groq API | Vision analysis and question answering |
| Pydantic | Data validation |
| SQLAlchemy | Database operations |
| SQLite | Persistent analysis records |
| Streamlit | Interactive dashboard |
| Pytest | Automated testing |

## 4. Project Setup

### Requirements

- Python 3.12
- Groq API key
- Internet connection for API access and model downloads

### Installation

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Dronewatch

uv python install 3.12
uv venv --python 3.12 venv312
.\venv312\Scripts\Activate.ps1

uv pip install -r requirements.txt
```

### Environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_vision_model_id
FRAME_INTERVAL_SECONDS=2
MAX_FRAME_WIDTH=1280
```

Never commit your actual API key.

### Run the application

```powershell
streamlit run app.py
```

## 5. Running Tests

Execute:

```powershell
pytest -v
```

The current automated test suite covers:

- Restricted-zone alert generation.
- Unknown-zone safety behaviour.
- Nighttime loitering.
- Daytime activity.
- Nighttime vehicle presence.
- Pydantic validation.
- Object tracking continuity.
- Empty-frame handling.

Current result: **9 tests passed.**

## 6. Dataset and Telemetry

The prototype uses sample surveillance videos for testing, including street/campus footage and VIRAT video samples.

The video files are maintained locally in `data/sample_videos/`.

Drone telemetry is simulated using a predefined patrol route. GPS coordinates, altitude, speed and heading are generated for demonstration purposes and synchronized with sampled video timestamps.

**Important:** Simulated drone GPS coordinates do not represent the actual GPS location of detected people or vehicles.

Add the original dataset URLs and applicable licenses here before submission.

## 7. Security Reasoning and Limitations

- Object detection does not establish identity or authorization.
- Unknown people are not automatically classified as intruders.
- Security alerts depend on configured zones and rule conditions.
- The current zone manager returns `unknown` until property-specific boundaries are calibrated.
- The system processes sampled frames rather than every video frame, so brief events between samples can be missed.
- Object tracking can lose or switch IDs when detections are missed.
- Vision-model descriptions can be incomplete or inaccurate.
- Follow-up answers are limited to the information stored in the selected video's analysis records.

This prototype is intended for demonstration and human-assisted review, not autonomous security decisions.

## 8. Deployment

The intended hosting platform is Streamlit Community Cloud.

Configure the required secrets, including:

- `GROQ_API_KEY`
- `GROQ_MODEL`

Ensure the deployment environment installs all dependencies, including Ultralytics and its tracking dependencies.

SQLite and local file storage may be ephemeral on hosted platforms. A production deployment should use persistent database and object storage.

## 9. AI Assistance and Original Work

AI assistance was used during development for code explanations, debugging, implementation guidance and documentation.

The project integrates and tests the selected libraries, models, APIs, database and application components. Dataset sources, model dependencies and external tools should be acknowledged in the final submission.