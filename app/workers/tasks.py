import os
from app.core.celery_app import celery_app
from app.services.processor import VideoProcessor

@celery_app.task(name="process_video_task", bind=True)
def process_video_task(self, youtube_url: str):
    processor = VideoProcessor(youtube_url)
    try:
        result = processor.process()
        return result
    except Exception as e:
        self.update_state(state="FAILURE", meta={"error": str(e)})
        raise e
