# Editor Studios - AI Shorts Maker (Opus Pro Clone)

## 🚀 Overview
Editor Studios is a high-performance, automated platform that converts long-form YouTube videos into engaging, professional short-form content (TikToks, Reels, Shorts). The system leverages state-of-the-art AI models to handle downloading, transcription, viral highlight detection, face tracking, and dynamic captioning.

## ✨ Key Features
- **Smart Downloading**: Uses `yt-dlp` for robust, high-quality video and audio retrieval.
- **AI Transcription**: Integrated `Faster-Whisper` for millisecond-perfect word-level timestamps.
- **Viral Highlight Detection**: Powered by `GPT-4o` to identify high-impact hooks and climaxes with engagement scoring.
- **Visual Perfection (9:16)**: Uses `MediaPipe` for frame-by-frame face tracking and `FFmpeg` for smoothed, centered vertical cropping.
- **Hormozi-Style Captions**: Dynamic, animated, and punchy captions generated with `MoviePy`, perfectly synced with audio.
- **Secure Delivery Tunnel**: Fully automated `S3` integration with **Pre-signed URLs**, ensuring secure and private video delivery to users.

## 🏗️ Technical Architecture
The system is built with a modular, scalable backend:
- **FastAPI**: Main web framework for handling user submissions and status checks.
- **Celery + Redis**: Distributed task queue for asynchronous, heavy-lift video processing.
- **S3 Storage**: Secure cloud storage for processed artifacts.
- **Docker**: Fully containerized environment for consistent deployment.

### Core Pipeline Flow:
1. `User Submission` (YouTube URL) -> `FastAPI`
2. `Downloader` (yt-dlp) -> `Raw Video`
3. `Transcriber` (Whisper) -> `Word-level Transcript`
4. `Highlight Detector` (GPT-4o) -> `Timed Segments`
5. `Cropper` (MediaPipe + FFmpeg) -> `9:16 Vertical Video`
6. `Captioner` (MoviePy) -> `Hormozi-style Captions`
7. `S3 Service` -> `Secure Upload & Pre-signed URL Generation`

## 🛠️ Setup & Installation

### Prerequisites
- Docker & Docker Compose
- OpenAI API Key (for Highlight Detection)
- AWS/S3 Credentials (or LocalStack)

### Installation
1. Clone the repository.
2. Create a `.env` file based on `.env.example`:
   ```bash
   OPENAI_API_KEY=your_key_here
   S3_BUCKET_NAME=your_bucket
   AWS_ACCESS_KEY_ID=your_access_key
   AWS_SECRET_ACCESS_KEY=your_secret_key
   AWS_REGION=your_region
   ```
3. Build and run with Docker:
   ```bash
   docker-compose up --build
   ```

## 🧪 Verification
Run the end-to-end verification script to test the entire pipeline:
```bash
python test_pipeline.py \"https://www.youtube.com/watch?v=YOUR_VIDEO_ID\"
```

## 📝 Research & Development
The full technical research report and initial design specifications can be found in the `research_report.md` file.
