import os
import uuid
from app.services.downloader import Downloader
from app.services.transcriber import Transcriber
from app.services.highlight_detector import HighlightDetector
from app.services.cropper import Cropper
from app.services.captioner import Captioner

from app.core.config import TEMP_DIR, SHARED_DIR

from app.services.s3_service import S3Service

class VideoProcessor:
    def __init__(self, youtube_url: str):
        self.youtube_url = youtube_url
        self.session_id = str(uuid.uuid4())
        self.output_dir = os.path.join(TEMP_DIR, self.session_id)
        os.makedirs(self.output_dir, exist_ok=True)
        self.s3 = S3Service()

    def process(self):
        # 1. Download
        downloader = Downloader(self.youtube_url, self.output_dir)
        video_path = downloader.download()

        # 2. Transcribe
        transcriber = Transcriber(video_path)
        transcript_data = transcriber.transcribe()

        # 3. Find Highlights using LLM
        detector = HighlightDetector(transcript_data)
        highlights = detector.detect_highlights()

        # If no highlights detected, use a default one
        if not highlights:
            highlights = [{"title": "Full Video", "start": 0, "end": 60, "reason": "Default segment", "score": 5}]

        processed_clips = []
        for i, highlight in enumerate(highlights):
            # 4. Crop
            cropper = Cropper(video_path, highlight, self.output_dir)
            cropped_clip_path = cropper.crop(f"clip_{i}_cropped.mp4")

            # 5. Caption
            captioner = Captioner(cropped_clip_path, transcript_data, self.output_dir, highlight_start=highlight["start"])
            final_clip_path = captioner.add_captions(f"clip_{i}_final.mp4")
            
            # 6. Upload to S3
            object_name = f"outputs/{self.session_id}/clip_{i}.mp4"
            upload_success = self.s3.upload_file(final_clip_path, object_name)
            
            download_url = None
            if upload_success:
                download_url = self.s3.generate_presigned_url(object_name)

            processed_clips.append({
                "title": highlight.get("title", f"Clip {i}"),
                "url": download_url,
                "score": highlight.get("score", 0),
                "reason": highlight.get("reason", "")
            })

        return {
            "session_id": self.session_id,
            "clips": processed_clips,
            "transcript": transcript_data["full_text"]
        }
