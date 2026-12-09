from fastapi import APIRouter

from schemas.common import ApiResponse


router = APIRouter(tags=["公共"])


@router.get("/api/health", response_model=ApiResponse[dict])
def health_check():
    """Return a successful envelope when the server is ready."""

    return {
        "code": 0,
        "message": "success",
        "data": {"status": "ok"},
    }
