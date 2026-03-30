"""AI video generation module - Google Veo."""

import os
import time
import subprocess
import shutil

from google import genai
from google.genai import types

from modules.image_generator import _get_client


def _seconds_to_timecode(seconds: float) -> str:
    """Convert seconds to filename-safe timecode string."""
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(int(mins), 60)
    ms = int((secs % 1) * 1000)
    return f"{hours:02d}_{int(mins):02d}_{int(secs):02d}_{ms:03d}"


def _trim_video(input_path: str, output_path: str, duration: float):
    """Trim video to exact duration with ffmpeg."""
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", input_path,
            "-t", str(duration),
            "-c", "copy",
            output_path,
        ],
        check=True, capture_output=True,
    )


def generate_video_for_segment(
    text: str,
    keywords: list[str],
    image_path: str = None,
    segment_id: int = 0,
    duration_sec: float = 5.0,
    model: str = "veo-3.0-fast-generate-001",
    output_dir: str = None,
) -> str:
    """Generate an AI video for a segment using Veo."""
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "temp")
        os.makedirs(output_dir, exist_ok=True)

    save_path = os.path.join(output_dir, f"ai_video_{segment_id:03d}.mp4")

    if os.path.exists(save_path):
        return save_path

    client = _get_client()

    kw_str = ", ".join(keywords) if keywords else ""
    prompt = (
        f"A cinematic video representing: '{text}'. "
        f"Key themes: {kw_str}. "
        f"Smooth camera movement, professional quality, dramatic lighting. "
        f"No text or letters. Modern, clean style suitable for YouTube."
    )

    generate_config = types.GenerateVideosConfig(
        aspect_ratio="16:9",
        number_of_videos=1,
    )

    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            img_bytes = f.read()

        mime = "image/png" if image_path.lower().endswith(".png") else "image/jpeg"
        ref_image = types.Image(image_bytes=img_bytes, mime_type=mime)
        op = client.models.generate_videos(
            model=model,
            prompt=prompt,
            image=ref_image,
            config=generate_config,
        )
    else:
        op = client.models.generate_videos(
            model=model,
            prompt=prompt,
            config=generate_config,
        )

    while not op.done:
        time.sleep(5)
        op = client.operations.get(op)

    if op.result and op.result.generated_videos:
        vid = op.result.generated_videos[0]
        vid_bytes = client.files.download(file=vid.video)
        with open(save_path, "wb") as f:
            f.write(vid_bytes)
        return save_path

    return None


def generate_clip(
    segment,
    video_info: dict,
    language: str = "ko",
    output_format: str = "mp4",
    image_model: str = "nano-banana-pro-preview",
    video_model: str = "veo-3.0-fast-generate-001",
    temp_dir: str = None,
    output_dir: str = None,
) -> dict:
    """Generate a complete clip (image + video) for one segment.

    Returns dict with image_path, video_path, clip_path.
    """
    from modules.image_generator import generate_image_for_segment

    duration = segment.end - segment.start
    if duration <= 0:
        return None

    # Step 1: Generate image
    image_path = generate_image_for_segment(
        text=segment.text,
        keywords=segment.keywords,
        language=language,
        width=video_info["width"],
        height=video_info["height"],
        segment_id=segment.id,
        model=image_model,
        output_dir=temp_dir,
    )

    if image_path is None:
        return None

    # Step 2: Generate video
    video_path = generate_video_for_segment(
        text=segment.text,
        keywords=segment.keywords,
        image_path=image_path,
        segment_id=segment.id,
        duration_sec=duration,
        model=video_model,
        output_dir=temp_dir,
    )

    if video_path is None:
        return {"image_path": image_path, "video_path": None, "clip_path": None}

    # Step 3: Trim to exact duration
    start_tc = _seconds_to_timecode(segment.start)
    filename = f"clip_{segment.id:03d}_{start_tc}.{output_format}"
    clip_path = os.path.join(output_dir, filename)

    try:
        _trim_video(video_path, clip_path, duration)
    except Exception:
        shutil.copy(video_path, clip_path)

    return {
        "image_path": image_path,
        "video_path": video_path,
        "clip_path": clip_path,
    }
