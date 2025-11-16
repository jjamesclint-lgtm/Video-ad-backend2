import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models.request_models import AdRequest
from services.openai_service import generate_script
from services.pika_service import generate_scene_video
from services.ffmpeg_service import assemble_final_video
from services.storage_service import upload_file_public_url

app = FastAPI(title="AI Video Ad Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ok", "service": "AI Video Ad Generator Backend"}

@app.post("/generate")
async def generate_ad(req: AdRequest):
    try:
        script = await generate_script(req.brand, req.product, req.style)
        scene_path = await generate_scene_video(script)
        final_path = await assemble_final_video([scene_path], None)
        public_url = upload_file_public_url(final_path)
        return {"videoUrl": public_url, "script": script}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
