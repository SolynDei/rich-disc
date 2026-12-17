"""Legacy import shim — delegates to src.services.uploader."""
from src.services.uploader import detect_mime_and_ext, upload_image_b64, upload_image_bytes

__all__ = ["detect_mime_and_ext", "upload_image_b64", "upload_image_bytes"]
