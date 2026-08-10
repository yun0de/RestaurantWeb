from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 24_000_000
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image_upload(uploaded_file):
    if uploaded_file.size > MAX_IMAGE_BYTES:
        raise ValidationError("Image must be 5 MB or smaller.")

    if Path(uploaded_file.name).suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError("Use a JPG, PNG, or WebP image.")

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as image:
            if image.format not in ALLOWED_IMAGE_FORMATS:
                raise ValidationError("Use a valid JPG, PNG, or WebP image.")
            width, height = image.size
            if width * height > MAX_IMAGE_PIXELS:
                raise ValidationError("Image dimensions are too large.")
            image.verify()
    except (OSError, UnidentifiedImageError):
        raise ValidationError("The uploaded file is not a valid image.")
    finally:
        uploaded_file.seek(0)
