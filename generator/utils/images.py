"""WebP conversion for uploaded and existing images."""

import io
import os

from PIL import Image, ImageOps

MAX_WIDTH = 1920
WEBP_QUALITY = 82
CONVERTIBLE_SUFFIXES = {'.png', '.jpg', '.jpeg'}
ALPHA_MODES = {'RGBA', 'LA', 'PA'}


def is_convertible(filename):
    return os.path.splitext(filename)[1].lower() in CONVERTIBLE_SUFFIXES


def to_webp(source, max_width=MAX_WIDTH, quality=WEBP_QUALITY):
    """Return WebP bytes, or None for animated images."""
    if hasattr(source, 'seek'):
        source.seek(0)

    with Image.open(source) as img:
        if getattr(img, 'n_frames', 1) > 1:
            return None

        # Apply EXIF rotation.
        img = ImageOps.exif_transpose(img)

        # WebP accepts only RGB and RGBA.
        target = 'RGBA' if img.mode in ALPHA_MODES or 'transparency' in img.info else 'RGB'
        if img.mode != target:
            img = img.convert(target)

        # thumbnail preserves aspect ratio and never upscales.
        img.thumbnail((max_width, img.height), Image.LANCZOS)

        buffer = io.BytesIO()
        img.save(buffer, format='WEBP', quality=quality, method=6)
        return buffer.getvalue()
