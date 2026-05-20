from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.workers.tasks import process_video_task
from app.core.celery_app import celery_app

router = APIRouter()

class VideoRequest(BaseModel):
    youtube_url: str

@router.post("/process")
async def process_video(request: VideoRequest):
    task = process_video_task.delay(request.youtube_url)
    return {"task_id": task.id, "status": "queued"}

@router.get("/status/{task_id}")
async def get_status(task_id: str):
    task_result = celery_app.AsyncResult(task_id)
    
    response = {
        "task_id": task_id,
        "status": task_result.status,
        "result": None
    }
    
    if task_result.ready():
        if task_result.status == "SUCCESS":
            response["result"] = task_result.result
        else:
            response["error"] = str(task_result.result)
            
    return response
