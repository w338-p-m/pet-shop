"""Backward-compatible application entrypoint.

The project now uses the modular application from main.py. Keeping this
wrapper means both of these commands run the same merged backend:

    uvicorn app:app --reload --port 8000
    uvicorn main:app --reload --port 8000
"""

from main import app


__all__ = ["app"]
