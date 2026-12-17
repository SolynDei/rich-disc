"""Legacy import shim — delegates to src.services.media_search."""
from src.services.media_search import search_media_service

__all__ = ["search_media_service"]
