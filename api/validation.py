import base64
import binascii
import os

MAX_BYTES = 4 * 1024 * 1024
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".mp4", ".webm"}


class ValidationError(ValueError):
    pass


def parse_upload(body):
    if not isinstance(body, dict):
        raise ValidationError("body must be a JSON object")
    filename = os.path.basename(str(body.get("filename", "")))
    if not filename:
        raise ValidationError("filename is required")
    extension = os.path.splitext(filename)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ValidationError("file type not allowed")
    description = str(body.get("description", ""))[:500]
    try:
        data = base64.b64decode(str(body.get("content_base64", "")), validate=True)
    except (binascii.Error, ValueError):
        raise ValidationError("content_base64 is not valid base64")
    if not data:
        raise ValidationError("file is empty")
    if len(data) > MAX_BYTES:
        raise ValidationError("file too large (max 4 MB)")
    return filename, description, data
