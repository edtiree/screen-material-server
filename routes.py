"""API route definitions."""

import os
import shutil
import uuid
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel

from job_store import create_job, get_job, delete_job, SegmentData, Clip
from modules import config
from modules.stt import get_video_info, extract_audio, transcribe_audio, merge_segments
from modules.keywords import extract_keywords_with_emoji
from modules.image_generator import init_client as init_genai
from modules.video_generator import generate_clip as generate_segment_clip
from modules.exporter import create_zip

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=2)


# ── Request models ──

class TranscribeRequest(BaseModel):
    model_size: str = "base"
    language: str | None = None


class GenerateRequest(BaseModel):
    segment_ids: list[int]
    image_model: str = "nano-banana-pro-preview"
    video_model: str = "veo-3.0-fast-generate-001"


# ── Helpers ──

def _ensure_genai():
    """Ensure Google GenAI client is initialised."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY environment variable is not set.")
    init_genai(api_key)


def _job_or_404(job_id: str):
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
    return job


# ── POST /api/upload ──

@router.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    """Upload a video file and extract metadata."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")

    allowed_ext = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_ext:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

    job = create_job(file.filename)
    upload_dir = config.job_upload_dir(job.job_id)
    save_path = os.path.join(upload_dir, file.filename)

    # Save uploaded file
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Extract metadata with ffprobe
    try:
        metadata = get_video_info(save_path)
        job.metadata = metadata
    except Exception as e:
        job.fail(f"Failed to read video info: {e}")
        raise HTTPException(status_code=422, detail=f"Cannot read video metadata: {e}")

    return {
        "job_id": job.job_id,
        "filename": file.filename,
        "metadata": metadata,
    }


# ── POST /api/jobs/{job_id}/transcribe ──

def _run_transcription(job_id: str, model_size: str, language: str | None):
    """Background transcription task."""
    job = get_job(job_id)
    if job is None:
        return

    try:
        job.update_status("processing", "extracting_audio", 0.1)

        upload_dir = config.job_upload_dir(job_id)
        temp_dir = config.job_temp_dir(job_id)
        video_path = os.path.join(upload_dir, job.filename)

        # Step 1: Extract audio
        audio_path = extract_audio(video_path, temp_dir)
        job.update_status("processing", "transcribing", 0.3)

        # Step 2: Transcribe with Whisper
        raw_segments, detected_lang = transcribe_audio(audio_path, model_size, language)
        job.update_status("processing", "merging_segments", 0.7)

        # Step 3: Merge into sentences
        segments = merge_segments(raw_segments, detected_lang)
        job.detected_language = detected_lang

        # Step 4: Extract keywords for each segment
        job.update_status("processing", "extracting_keywords", 0.8)
        segment_data_list = []
        for seg in segments:
            keywords, emoji = extract_keywords_with_emoji(seg.text, detected_lang)
            sd = SegmentData(
                id=seg.id,
                start=seg.start,
                end=seg.end,
                text=seg.text,
            )
            sd.keywords = keywords
            sd.emoji = emoji
            sd.enabled = True
            segment_data_list.append(sd)

        job.segments = segment_data_list

        # Cleanup temp audio
        if os.path.exists(audio_path):
            os.remove(audio_path)

        job.update_status("transcribed", "done", 1.0)

    except Exception as e:
        job.fail(str(e))


@router.post("/jobs/{job_id}/transcribe")
async def transcribe(job_id: str, body: TranscribeRequest = TranscribeRequest()):
    """Start transcription in background."""
    job = _job_or_404(job_id)

    if job.status not in ("uploaded", "transcribed", "failed"):
        raise HTTPException(status_code=409, detail=f"Job is currently {job.status}. Cannot start transcription.")

    job.update_status("processing", "queued", 0.0)
    executor.submit(_run_transcription, job_id, body.model_size, body.language)

    return {"status": "processing", "job_id": job_id}


# ── GET /api/jobs/{job_id}/status ──

@router.get("/jobs/{job_id}/status")
async def get_status(job_id: str):
    """Poll job status."""
    job = _job_or_404(job_id)
    return job.to_status_dict()


# ── GET /api/jobs/{job_id}/segments ──

@router.get("/jobs/{job_id}/segments")
async def get_segments(job_id: str):
    """Get transcription results (segments with keywords)."""
    job = _job_or_404(job_id)

    if not job.segments:
        raise HTTPException(status_code=404, detail="No segments available. Run transcription first.")

    return {
        "segments": [s.to_dict() for s in job.segments],
        "language": job.detected_language,
        "total": len(job.segments),
    }


# ── POST /api/jobs/{job_id}/generate ──

def _run_generation(job_id: str, segment_ids: list[int], image_model: str, video_model: str):
    """Background generation task."""
    job = get_job(job_id)
    if job is None:
        return

    try:
        _ensure_genai()

        temp_dir = config.job_temp_dir(job_id)
        output_dir = config.job_output_dir(job_id)

        # Find matching segments
        selected = [s for s in job.segments if s.id in segment_ids]
        total = len(selected)

        if total == 0:
            job.fail("No matching segments found.")
            return

        job.clips = []

        for i, seg_data in enumerate(selected):
            job.update_status(
                "generating",
                f"generating_segment_{seg_data.id} ({i+1}/{total})",
                i / total,
            )

            # Build a lightweight segment object for the generator
            class _Seg:
                pass

            seg = _Seg()
            seg.id = seg_data.id
            seg.start = seg_data.start
            seg.end = seg_data.end
            seg.text = seg_data.text
            seg.keywords = seg_data.keywords
            seg.enabled = True

            result = generate_segment_clip(
                segment=seg,
                video_info=job.metadata,
                language=job.detected_language,
                image_model=image_model,
                video_model=video_model,
                temp_dir=temp_dir,
                output_dir=output_dir,
            )

            if result:
                clip = Clip(
                    clip_id=str(uuid.uuid4()),
                    segment_id=seg_data.id,
                    text=seg_data.text,
                    start=seg_data.start,
                    end=seg_data.end,
                )
                clip.image_path = result.get("image_path")
                clip.video_path = result.get("clip_path") or result.get("video_path")
                job.clips.append(clip)

            job.update_status(
                "generating",
                f"completed_segment_{seg_data.id} ({i+1}/{total})",
                (i + 1) / total,
            )

        job.update_status("completed", "done", 1.0)

    except Exception as e:
        job.fail(str(e))


@router.post("/jobs/{job_id}/generate")
async def generate(job_id: str, body: GenerateRequest):
    """Start AI visual generation for selected segments."""
    job = _job_or_404(job_id)

    if not job.segments:
        raise HTTPException(status_code=400, detail="No segments available. Run transcription first.")

    if job.status == "generating":
        raise HTTPException(status_code=409, detail="Generation already in progress.")

    job.update_status("generating", "queued", 0.0)
    executor.submit(_run_generation, job_id, body.segment_ids, body.image_model, body.video_model)

    return {"status": "processing", "job_id": job_id}


# ── GET /api/jobs/{job_id}/results ──

@router.get("/jobs/{job_id}/results")
async def get_results(job_id: str, request: Request):
    """Get generated clips."""
    job = _job_or_404(job_id)

    base_url = str(request.base_url).rstrip("/")

    clips_out = []
    for clip in job.clips:
        d = clip.to_dict()
        # Convert absolute paths to URLs via /files/ mount
        if clip.image_path and os.path.exists(clip.image_path):
            rel = os.path.relpath(clip.image_path, config.DATA_DIR)
            d["image_url"] = f"{base_url}/files/{rel}"
        if clip.video_path and os.path.exists(clip.video_path):
            rel = os.path.relpath(clip.video_path, config.DATA_DIR)
            d["video_url"] = f"{base_url}/files/{rel}"
        clips_out.append(d)

    return {
        "clips": clips_out,
        "total": len(clips_out),
        "status": job.status,
    }


# ── GET /api/jobs/{job_id}/download/{clip_id} ──

@router.get("/jobs/{job_id}/download/{clip_id}")
async def download_clip(job_id: str, clip_id: str):
    """Download a single generated clip."""
    job = _job_or_404(job_id)

    clip = next((c for c in job.clips if c.clip_id == clip_id), None)
    if clip is None:
        raise HTTPException(status_code=404, detail=f"Clip {clip_id} not found.")

    if not clip.video_path or not os.path.exists(clip.video_path):
        raise HTTPException(status_code=404, detail="Clip file not found on disk.")

    return FileResponse(
        clip.video_path,
        media_type="video/mp4",
        filename=os.path.basename(clip.video_path),
    )


# ── GET /api/jobs/{job_id}/download-all ──

@router.get("/jobs/{job_id}/download-all")
async def download_all(job_id: str):
    """Download all clips as a ZIP file."""
    job = _job_or_404(job_id)

    if not job.clips:
        raise HTTPException(status_code=404, detail="No clips available.")

    clip_paths = [c.video_path for c in job.clips if c.video_path and os.path.exists(c.video_path)]
    if not clip_paths:
        raise HTTPException(status_code=404, detail="No clip files found on disk.")

    output_dir = config.job_output_dir(job_id)
    zip_path = os.path.join(output_dir, "screen_materials.zip")
    create_zip(clip_paths, zip_path)

    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename="screen_materials.zip",
    )


# ── DELETE /api/jobs/{job_id} ──

@router.delete("/jobs/{job_id}")
async def delete_job_endpoint(job_id: str):
    """Clean up a job and its files."""
    job = _job_or_404(job_id)

    # Remove job files from disk
    job_data_dir = os.path.join(config.DATA_DIR, job_id)
    if os.path.exists(job_data_dir):
        shutil.rmtree(job_data_dir, ignore_errors=True)

    delete_job(job_id)

    return {"status": "deleted", "job_id": job_id}
