"""Speech-to-text module - Whisper transcription."""

import os
import json
import subprocess
from dataclasses import dataclass, field


@dataclass
class Segment:
    id: int
    start: float
    end: float
    text: str
    keywords: list = field(default_factory=list)
    icon: str = ""
    enabled: bool = True


def get_video_info(video_path: str) -> dict:
    """Extract video metadata (resolution, FPS, duration) via ffprobe."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_streams", "-show_format", video_path,
        ],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(result.stdout)
    video_stream = next(
        s for s in data["streams"] if s["codec_type"] == "video"
    )

    fps_parts = video_stream["r_frame_rate"].split("/")
    fps = round(int(fps_parts[0]) / int(fps_parts[1]), 2)

    duration = float(data["format"]["duration"])
    mins, secs = divmod(int(duration), 60)
    hours, mins = divmod(mins, 60)

    return {
        "width": int(video_stream["width"]),
        "height": int(video_stream["height"]),
        "fps": fps,
        "duration": duration,
        "duration_str": f"{hours:02d}:{mins:02d}:{secs:02d}",
    }


def extract_audio(video_path: str, output_dir: str) -> str:
    """Extract audio from video as WAV (16kHz mono)."""
    audio_path = os.path.join(output_dir, "audio.wav")
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", video_path,
            "-ar", "16000", "-ac", "1", "-f", "wav", audio_path,
        ],
        check=True, capture_output=True,
    )
    return audio_path


def transcribe_audio(
    audio_path: str,
    model_size: str = "base",
    language: str = None,
) -> tuple[list, str]:
    """Transcribe audio with Whisper, returning raw segments and detected language."""
    import whisper

    model = whisper.load_model(model_size)
    result = model.transcribe(
        audio_path,
        language=language,
        word_timestamps=True,
        verbose=False,
    )

    detected_lang = result.get("language", "unknown")
    raw_segments = result["segments"]

    return raw_segments, detected_lang


def merge_segments(raw_segments: list, language: str) -> list[Segment]:
    """Merge Whisper segments into sentence-level Segments."""
    return _merge_into_sentences(raw_segments, language)


def transcribe_video(
    video_path: str,
    model_size: str = "base",
    language: str = None,
    temp_dir: str = None,
) -> tuple[list[Segment], str]:
    """Full pipeline: extract audio -> transcribe -> merge into sentences."""
    if temp_dir is None:
        temp_dir = os.path.dirname(video_path)

    audio_path = extract_audio(video_path, temp_dir)

    import whisper
    model = whisper.load_model(model_size)
    result = model.transcribe(
        audio_path,
        language=language,
        word_timestamps=True,
        verbose=False,
    )

    detected_lang = result.get("language", "unknown")
    raw_segments = result["segments"]
    segments = _merge_into_sentences(raw_segments, detected_lang)

    # Clean up temp audio
    if os.path.exists(audio_path):
        os.remove(audio_path)

    return segments, detected_lang


def _is_sentence_end(text: str, language: str) -> bool:
    """Check if text ends a sentence."""
    text = text.rstrip()
    if not text:
        return False

    if text[-1] in ".!?\u3002\uff01\uff1f\u2026":
        return True

    if language == "ko":
        ko_endings = [
            "\ub2e4", "\uc694", "\uc8e0", "\uc9c0", "\ub2c8", "\uae4c",
            "\ub124", "\ub370", "\ub798", "\ub300", "\uac78",
            "\uc2b5\ub2c8\ub2e4", "\uc785\ub2c8\ub2e4", "\ud569\ub2c8\ub2e4", "\ub429\ub2c8\ub2e4",
            "\uc138\uc694", "\uc5d0\uc694", "\uc774\uc5d0\uc694", "\uc608\uc694",
            "\ub294\ub370\uc694", "\uac70\ub4e0\uc694", "\uc7a0\uc544\uc694", "\ub124\uc694",
            "\ub2c8\uae4c", "\ub2c8\ub2e4", "\ub294\ub370", "\uac70\ub4e0",
        ]
        for ending in sorted(ko_endings, key=len, reverse=True):
            if text.endswith(ending):
                return True

    return False


def _merge_into_sentences(raw_segments: list, language: str) -> list[Segment]:
    """Merge Whisper segments into sentence-level Segments."""
    if not raw_segments:
        return []

    sentences = []
    current_start = raw_segments[0]["start"]
    current_texts = []

    for seg in raw_segments:
        seg_text = seg["text"].strip()
        current_texts.append(seg_text)

        if _is_sentence_end(seg_text, language):
            merged_text = " ".join(current_texts).strip()
            if language == "ko":
                merged_text = "".join(current_texts).strip()
            sentences.append(
                Segment(
                    id=len(sentences),
                    start=round(current_start, 3),
                    end=round(seg["end"], 3),
                    text=merged_text,
                )
            )
            current_texts = []
            current_start = seg["end"]

    if current_texts:
        last_seg = raw_segments[-1]
        merged_text = " ".join(current_texts).strip()
        if language == "ko":
            merged_text = "".join(current_texts).strip()
        sentences.append(
            Segment(
                id=len(sentences),
                start=round(current_start, 3),
                end=round(last_seg["end"], 3),
                text=merged_text,
            )
        )

    return sentences


def format_time(seconds: float) -> str:
    """Convert seconds to HH:MM:SS.ms format."""
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(int(mins), 60)
    return f"{hours:02d}:{int(mins):02d}:{secs:05.2f}"
