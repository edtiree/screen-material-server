"""PIL-based frame rendering module - text card + icon overlay."""

import os

from PIL import Image, ImageDraw, ImageFont

from modules import config


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Load font with fallback chain supporting Linux/Railway."""
    # Try configured fonts first
    font_path = config.FONT_PRIMARY if bold else config.FONT_SECONDARY
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except (OSError, IOError):
            pass

    if config.FONT_KOREAN:
        try:
            return ImageFont.truetype(config.FONT_KOREAN, size)
        except (OSError, IOError):
            pass

    # Try fallback
    if config.FONT_FALLBACK:
        try:
            return ImageFont.truetype(config.FONT_FALLBACK, size)
        except (OSError, IOError):
            pass

    # Last resort: iterate through all known fallbacks
    for fb in config.FONT_FALLBACK_LIST:
        if os.path.exists(fb):
            try:
                return ImageFont.truetype(fb, size)
            except (OSError, IOError):
                continue

    return ImageFont.load_default()


def _wrap_text(
    text: str, font: ImageFont.FreeTypeFont, max_width: int
) -> list[str]:
    """Wrap text to fit max_width. Supports Korean and English."""
    lines = []
    current_line = ""

    for char in text:
        test_line = current_line + char
        bbox = font.getbbox(test_line)
        line_width = bbox[2] - bbox[0]
        if line_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = char
    if current_line:
        lines.append(current_line)

    return lines


def _draw_rounded_rect(
    draw: ImageDraw.ImageDraw,
    x: int, y: int, w: int, h: int,
    radius: int,
    fill: tuple,
):
    """Draw a rounded rectangle."""
    r = min(radius, w // 2, h // 2)
    draw.rounded_rectangle(
        [x, y, x + w, y + h], radius=r, fill=fill,
    )


def render_frame(
    width: int,
    height: int,
    text: str,
    keywords: list[str],
    icon: str = "",
    bg_mode: str = "solid",
    bg_color: tuple = None,
    progress: float = 1.0,
    card_position: str = "center",
) -> Image.Image:
    """Render a single frame with text card overlay."""
    if bg_mode == "transparent":
        frame_bg = (0, 0, 0, 0)
    elif bg_color:
        frame_bg = bg_color
    else:
        frame_bg = (0, 0, 0, 255)

    img = Image.new("RGBA", (width, height), frame_bg)
    draw = ImageDraw.Draw(img)

    keyword_font_size = max(36, int(height * 0.04))
    text_font_size = max(24, int(height * 0.028))
    icon_display_size = max(48, int(height * 0.06))

    keyword_font = _load_font(keyword_font_size, bold=True)
    text_font = _load_font(text_font_size, bold=False)

    padding = config.CARD_PADDING
    max_text_width = int(width * 0.7)

    keyword_text = " ".join(keywords) if keywords else text[:20]
    keyword_lines = _wrap_text(keyword_text, keyword_font, max_text_width)
    text_lines = _wrap_text(text, text_font, max_text_width)

    icon_height = icon_display_size + 15
    keyword_height = sum(
        keyword_font.getbbox(line)[3] - keyword_font.getbbox(line)[1] + 8
        for line in keyword_lines
    ) if keyword_lines else 0
    separator_height = 20
    text_height = sum(
        text_font.getbbox(line)[3] - text_font.getbbox(line)[1] + 6
        for line in text_lines
    ) if text_lines else 0

    card_content_h = icon_height + keyword_height + separator_height + text_height
    card_h = card_content_h + padding * 2
    card_w = max_text_width + padding * 2

    card_x = (width - card_w) // 2
    if card_position == "lower":
        card_y = height - card_h - int(height * 0.15)
    else:
        card_y = (height - card_h) // 2

    slide_offset = int(config.SLIDE_DISTANCE * (1.0 - progress))
    card_y += slide_offset
    alpha = int(255 * min(1.0, progress))

    card_bg_alpha = int(config.BG_COLOR[3] * min(1.0, progress))
    _draw_rounded_rect(
        draw, card_x, card_y, card_w, card_h,
        radius=config.CARD_BORDER_RADIUS,
        fill=(config.BG_COLOR[0], config.BG_COLOR[1], config.BG_COLOR[2], card_bg_alpha),
    )

    content_x = card_x + padding
    content_y = card_y + padding

    # Icon (rendered as text - skip emoji font on Linux for simplicity)
    if icon:
        icon_font = _load_font(icon_display_size, bold=True)
        try:
            draw.text((content_x, content_y), icon, font=icon_font, fill=(255, 255, 255, alpha))
        except Exception:
            pass
    content_y += icon_height

    for line in keyword_lines:
        draw.text(
            (content_x, content_y),
            line,
            font=keyword_font,
            fill=(config.ACCENT_COLOR[0], config.ACCENT_COLOR[1], config.ACCENT_COLOR[2], alpha),
        )
        bbox = keyword_font.getbbox(line)
        content_y += bbox[3] - bbox[1] + 8

    content_y += 5
    line_alpha = int(100 * min(1.0, progress))
    draw.line(
        [(content_x, content_y), (content_x + int(max_text_width * 0.3), content_y)],
        fill=(255, 255, 255, line_alpha),
        width=2,
    )
    content_y += separator_height

    for line in text_lines:
        draw.text(
            (content_x, content_y),
            line,
            font=text_font,
            fill=(config.TEXT_COLOR[0], config.TEXT_COLOR[1], config.TEXT_COLOR[2], alpha),
        )
        bbox = text_font.getbbox(line)
        content_y += bbox[3] - bbox[1] + 6

    return img
