"""Server-adapted configuration."""

import os

# Paths
# __file__ is server/modules/config.py
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))        # server/modules/
SERVER_DIR = os.path.dirname(_THIS_DIR)                        # server/
BASE_DIR = SERVER_DIR
DATA_DIR = os.path.join(SERVER_DIR, "data")
TEMP_DIR = os.path.join(DATA_DIR, "temp")
OUTPUT_DIR = os.path.join(DATA_DIR, "output")

# Video defaults
DEFAULT_FPS = 30
DEFAULT_RESOLUTION = (1920, 1080)

# Whisper
WHISPER_MODEL = "base"
WHISPER_LANGUAGE = None  # None = auto-detect

# Fonts - with Linux/Railway fallbacks
FONT_PRIMARY = os.environ.get("FONT_PRIMARY", "")
FONT_SECONDARY = os.environ.get("FONT_SECONDARY", "")
FONT_KOREAN = os.environ.get("FONT_KOREAN", "")

# Linux system font fallbacks (Railway / Docker)
_LINUX_FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]

# macOS fallbacks
_MACOS_FALLBACKS = [
    os.path.expanduser("~/Library/Fonts/Pretendard-Bold.otf"),
    os.path.expanduser("~/Library/Fonts/Pretendard-Medium.otf"),
    os.path.expanduser("~/Library/Fonts/NanumSquareNeoOTF-Bd.otf"),
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
]

FONT_FALLBACK_LIST = _MACOS_FALLBACKS + _LINUX_FALLBACKS

# Find a working fallback
FONT_FALLBACK = None
for _f in FONT_FALLBACK_LIST:
    if os.path.exists(_f):
        FONT_FALLBACK = _f
        break

# Rendering
TEXT_COLOR = (255, 255, 255)
BG_COLOR = (30, 30, 30, 200)
ACCENT_COLOR = (0, 123, 255)
CARD_PADDING = 40
CARD_BORDER_RADIUS = 20
ICON_SIZE = 80

# Animation
FADE_IN_DURATION = 0.3
FADE_OUT_DURATION = 0.3
SLIDE_DISTANCE = 50


def ensure_dirs():
    """Create all required directories."""
    os.makedirs(TEMP_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def job_dir(job_id: str) -> str:
    """Return the data directory for a specific job."""
    d = os.path.join(DATA_DIR, job_id)
    os.makedirs(d, exist_ok=True)
    return d


def job_upload_dir(job_id: str) -> str:
    d = os.path.join(DATA_DIR, job_id, "uploads")
    os.makedirs(d, exist_ok=True)
    return d


def job_temp_dir(job_id: str) -> str:
    d = os.path.join(DATA_DIR, job_id, "temp")
    os.makedirs(d, exist_ok=True)
    return d


def job_output_dir(job_id: str) -> str:
    d = os.path.join(DATA_DIR, job_id, "output")
    os.makedirs(d, exist_ok=True)
    return d
