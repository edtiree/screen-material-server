"""AI image generation module - Google Gemini."""

import os

from PIL import Image
from google import genai
from google.genai import types

_client = None


def init_client(api_key: str = None):
    """Initialize Google GenAI client. Uses env var if no key provided."""
    global _client
    if api_key is None:
        api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is not set.")
    _client = genai.Client(api_key=api_key)


def _get_client():
    if _client is None:
        # Try auto-init from environment
        api_key = os.environ.get("GOOGLE_API_KEY")
        if api_key:
            init_client(api_key)
        else:
            raise RuntimeError("Google API key is not configured.")
    return _client


def generate_prompt(text: str, keywords: list[str], language: str = "ko") -> str:
    """Use Gemini to analyze script and create an optimized image prompt."""
    client = _get_client()

    kw_str = ", ".join(keywords) if keywords else ""

    analysis_prompt = f"""You are an expert visual director for YouTube videos.

A narrator says: "{text}"
Keywords: {kw_str}

Your job: Create ONE detailed image generation prompt (in English) that visually represents this sentence in a way that helps viewers instantly understand the meaning.

Rules:
- Describe a specific, concrete visual scene (not abstract)
- Include composition, lighting, color mood, camera angle
- Must be cinematic, professional quality, suitable for YouTube
- NEVER include any text, letters, words, or UI elements in the image
- The image should work as a background visual that supports the narration
- Keep it under 100 words
- Output ONLY the prompt, nothing else"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=analysis_prompt,
        )
        optimized = response.text.strip().strip('"')
        return optimized
    except Exception:
        return (
            f"A cinematic, high-quality illustration representing: '{text}'. "
            f"Key themes: {kw_str}. "
            f"Style: modern, clean, professional, YouTube video background. "
            f"No text, no letters, no words. "
            f"Photorealistic or digital art, dramatic lighting, 16:9 aspect ratio."
        )


def generate_image_for_segment(
    text: str,
    keywords: list[str],
    language: str = "ko",
    width: int = 1920,
    height: int = 1080,
    segment_id: int = 0,
    model: str = "nano-banana-pro-preview",
    output_dir: str = None,
) -> str:
    """Generate an AI image for a segment."""
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "temp")
        os.makedirs(output_dir, exist_ok=True)

    save_path = os.path.join(output_dir, f"ai_image_{segment_id:03d}.png")

    if os.path.exists(save_path):
        return save_path

    client = _get_client()
    prompt = generate_prompt(text, keywords, language)

    response = client.models.generate_content(
        model=model,
        contents=f"Generate an image: {prompt}",
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE", "TEXT"],
        ),
    )

    for part in response.candidates[0].content.parts:
        if part.inline_data and part.inline_data.mime_type.startswith("image/"):
            with open(save_path, "wb") as f:
                f.write(part.inline_data.data)

            img = Image.open(save_path)
            if img.size != (width, height):
                img = img.resize((width, height), Image.LANCZOS)
                img.save(save_path, "PNG")

            return save_path

    return None
