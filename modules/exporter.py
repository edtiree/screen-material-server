"""Export module - ZIP download."""

import os
import zipfile


def create_zip(clip_paths: list[str], output_path: str) -> str:
    """Bundle clip files into a ZIP archive."""
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in clip_paths:
            if os.path.exists(path):
                zf.write(path, os.path.basename(path))
    return output_path
