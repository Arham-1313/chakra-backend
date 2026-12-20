"""WebP conversion for uploaded and existing images."""

import io
import os
from hashlib import sha256

from lxml import etree as ET
from PIL import Image, ImageOps

from generator.utils.parse_xml import parse_xml_file

MAX_WIDTH = 1920
WEBP_QUALITY = 82
CONVERTIBLE_SUFFIXES = {'.png', '.jpg', '.jpeg'}
ALPHA_MODES = {'RGBA', 'LA', 'PA'}
ASSET_REF_PREFIX = './assets/'  # how page XML points at its uploaded images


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


def page_images(xml_path, assets_dir, pk):
    """Names in assets_dir saved under this pk or referenced by the page XML.

    A page whose row was recreated keeps images named after its previous pk.
    """
    if not os.path.isdir(assets_dir):
        return set()
    stored = set(os.listdir(assets_dir))
    prefix = sha256(str(pk).encode('utf-8')).hexdigest()
    return {name for name in stored if name.startswith(prefix)} | (_referenced_assets(xml_path) & stored)


def _referenced_assets(xml_path):
    try:
        tree = parse_xml_file(xml_path)
    except (OSError, ET.XMLSyntaxError):
        return set()
    return {
        value[len(ASSET_REF_PREFIX) :]
        for element in tree.iter()
        for value in element.attrib.values()
        if value.startswith(ASSET_REF_PREFIX)
    }
