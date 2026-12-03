import uuid
import shutil
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .config import UPLOAD_DIR, PUBLIC_BASE_URL, FAL_KEY
from .analyzer import detect_scenes
from . import fal_provider


app = FastAPI(title="BUBU Video Replicate Agent")

JOBS = {}


class SceneEdit(BaseModel):
    description: str
    prompt: str


class GenerateRequest(BaseModel):
    job_id: str
    scenes: list[SceneEdit]


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "fal_configured": bool(FAL_KEY)
    }


@app.post("/api/analyze")
async def analyze(
    reference_video: UploadFile = File(...),
    product_image: UploadFile = File(...)
):
    job_id = uuid.uuid4().hex

    video_path = UPLOAD_DIR / f"{job_id}_{Path(reference_video.filename).name}"
    image_path = UPLOAD_DIR / f"{job_id}_{Path(product_image.filename).name}"

    with video_path.open("wb") as f:
        shutil.copyfileobj(reference_video.file, f)

    with image_path.open("wb") as f:
        shutil.copyfileobj(product_image.file, f)

    scenes = detect_scenes(video_path)

    JOBS[job_id] = {
        "video": str(video_path),
        "image": str(image_path),
        "scenes": scenes,
        "tasks": []
    }

    return {
        "job_id": job_id,
        "scenes": scenes
    }


@app.post("/api/generate")
def generate(req: GenerateRequest):
    job = JOBS.get(req.job_id)

    if not job:
        raise HTTPException(
            404,
            "任务不存在；服务重启后内存任务会清空"
        )

    if not PUBLIC_BASE_URL:
        raise HTTPException(
            400,
            "请先配置 PUBLIC_BASE_URL 公网 HTTPS 地址"
        )

    image_name = Path(job["image"]).name
    image_url = f"{PUBLIC_BASE_URL}/uploads/{image_name}"

    tasks = []

    for scene in req.scenes:
        try:
            task = fal_provider.submit_image_to_video(
                image_url,
                scene.prompt
            )

            tasks.append({
                "request_id": task.request_id,
                "status": "submitted"
            })

        except Exception as e:
            tasks.append({
                "status": "error",
                "message": str(e)
            })

    job["tasks"] = tasks

    return {
        "tasks": tasks
    }


@app.get("/api/status/{request_id}")
def status(request_id: str):
    try:
        result = fal_provider.get_status(request_id)
        return {
            "status": str(result)
        }

    except Exception as e:
        raise HTTPException(400, str(e))


@app.get("/api/result/{request_id}")
def result(request_id: str):
    try:
        return fal_provider.get_result(request_id)

    except Exception as e:
        raise HTTPException(400, str(e))


@app.get("/uploads/{filename}")
def uploads(filename: str):
    path = UPLOAD_DIR / Path(filename).name

    if not path.exists():
        raise HTTPException(404, "文件不存在")

    return FileResponse(path)


app.mount(
    "/",
    StaticFiles(
        directory="app/static",
        html=True
    ),
    name="static"
)
