# Research Report: AI Shorts Maker (Opus Pro Alternative)

## 1. Overview
The goal is to build a high-performance, automated platform that converts long-form YouTube videos into engaging, "perfect" short-form content (TikToks, Reels, Shorts). The system will focus on:
- High-quality video downloading.
- AI-driven highlight detection.
- Intelligent face tracking and auto-cropping to 9:16.
- Dynamic, high-engagement captions (Hormozi style).
- Scalable cloud-based orchestration.

---

## 2. Core Components & Recommended Tech Stack

### 2.1 Video Downloading
- **Tool**: `yt-dlp`
- **Why**: The most robust and frequently updated tool for YouTube and 1000+ other sites.
- **Implementation**: Run as a subprocess or via a Python wrapper. Use flags for high-quality video/audio merge (`-f bestvideo+bestaudio`).

### 2.2 Transcription (Speech-to-Text)
- **Model**: `OpenAI Whisper` (specifically `faster-whisper` or `whisper-large-v3`)
- **Why**: State-of-the-art accuracy with word-level timestamps, essential for precise captioning.
- **Optimization**: Use GPU-accelerated versions for faster processing.

### 2.3 Virality & Highlight Detection
- **Method**: Hybrid Analysis
    - **LLM Analysis**: Pass the transcript to an LLM (GPT-4o or Claude 3.5 Sonnet) with a prompt to identify "hooks," "climax," and "summary" points. Ask for specific start/end timestamps.
    - **Audio Analysis**: Use `librosa` or `pydub` to detect volume peaks (laughter, shouting, clapping) which often correlate with highlights.
    - **Visual Analysis**: Scene change detection via `FFmpeg` or `PySceneDetect`.

### 2.4 Auto-Crop & Face Tracking (9:16 Perfection)
- **Models**: `MediaPipe` (Face Mesh/Detection) or `YOLOv8-face`.
- **Logic**:
    1. Detect the main speaker's face in each frame.
    2. Calculate a 9:16 bounding box centered on the face.
    3. Use a "sliding window" smoothing algorithm (e.g., Kalman filter or simple moving average) to prevent jerky camera movements when the person moves slightly.
    4. If no face is detected, default to the center of the frame or a pre-detected "saliency" area.
- **Orchestration**: `OpenCV` for coordinate calculation and `FFmpeg` for the actual crop/scale.

### 2.5 Dynamic Captions (Hormozi Style)
- **Library**: `MoviePy` (for complex layouts) or `FFmpeg` (for speed).
- **Style Elements**:
    - **Per-word highlighting**: Highlight the current word in a different color (e.g., yellow).
    - **Animations**: Subtle pop-in or scale-up effects.
    - **Emojis**: Map certain keywords to emojis (e.g., "money" -> 💰) via a simple dictionary or LLM.
- **Implementation**: Generate an `.ass` or `.srt` file with word-level timings, or use `MoviePy`'s `TextClip` for pixel-perfect styling.

### 2.6 Video Editing Orchestration
- **Backbone**: `FFmpeg` (The heavy lifter for cropping, merging, and encoding).
- **Python Wrapper**: `MoviePy` or `ffmpeg-python`.

---

## 3. System Architecture & The "Tunnel"

To ensure users can submit URLs and receive videos without direct file system access, we use a **presigned URL architecture**.

### 3.1 Data Flow
1. **Submit**: User submits a YouTube URL via the Frontend (React/Next.js).
2. **Queue**: Backend (FastAPI) validates the URL and adds a task to **Redis/Celery**.
3. **Download & Process**:
    - Worker downloads the video to a temporary volume.
    - Worker transcribes, finds highlights, tracks faces, and renders segments.
4. **Storage**: Finished `.mp4` files are uploaded to an **S3 Bucket**.
5. **Tunnel/Delivery**:
    - Worker generates an **S3 Presigned URL** (valid for 24 hours).
    - Worker updates the database (Turso/PostgreSQL) with the status and download link.
6. **Notify**: Frontend displays the video and download button once the task is marked "Done".

### 3.2 Security
- Files are never exposed via a public URL directly.
- The "Tunnel" is handled by the cloud provider's (AWS/GCP) secure presigned mechanism.

---

## 4. Implementation Plan (Quick Ship)

| Phase | Task | Tools |
|---|---|---|
| **Phase 1** | Basic Pipeline | `yt-dlp` + `Whisper` + `FFmpeg` (hard-cut clips) |
| **Phase 2** | Highlight AI | LLM (OpenAI API) for timestamp extraction |
| **Phase 3** | Face Tracking | `MediaPipe` integration for smart cropping |
| **Phase 4** | Perfection | Custom font, color mapping, and emoji injection for captions |
| **Phase 5** | Infrastructure | Celery workers + S3 + Frontend UI |

---

## 5. Reference Open Source Projects
- [AI-Youtube-Shorts-Generator](https://github.com/SamurAIGPT/AI-Youtube-Shorts-Generator) - Great reference for LLM-based clipping.
- [Auto-Editor](https://github.com/WyattBlue/auto-editor) - Excellent for silence removal and basic cut automation.
- [ClippedAI](https://github.com/Shaarav4795/ClippedAI) - Focuses on Opus Pro features.
