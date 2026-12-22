from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from dependencies import require_admin


router = APIRouter(tags=["上传"])

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_IMAGE_PIXELS = 12_000_000
MAX_IMAGE_SIDE = 6000

ALLOWED_FORMATS = {
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png"),
    "WEBP": (".webp", "image/webp"),
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


def normalize_image(content: bytes) -> tuple[bytes, str]:
    """Decode and re-encode an image, stripping metadata and extra payloads."""

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=422, detail="图片不能超过 2 MB")

    Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS
    try:
        with Image.open(BytesIO(content)) as image:
            image_format = image.format
            image.verify()
        if image_format not in ALLOWED_FORMATS:
            raise HTTPException(status_code=422, detail="仅支持 JPG、PNG、WebP 图片")

        with Image.open(BytesIO(content)) as image:
            if max(image.width, image.height) > MAX_IMAGE_SIDE:
                raise HTTPException(status_code=422, detail="图片尺寸过大")
            image.load()

            output = BytesIO()
            if image_format == "JPEG":
                if image.mode not in {"RGB", "L"}:
                    image = image.convert("RGB")
                image.save(output, format="JPEG", quality=90, optimize=True)
            elif image_format == "PNG":
                image.save(output, format="PNG", optimize=True)
            else:
                if image.mode not in {"RGB", "RGBA"}:
                    image = image.convert("RGBA")
                image.save(output, format="WEBP", quality=90)
    except HTTPException:
        raise
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError) as error:
        raise HTTPException(status_code=422, detail="文件不是有效图片") from error

    extension = ALLOWED_FORMATS[image_format][0]
    return output.getvalue(), extension


@router.post("/api/upload")
async def upload_image(
    file: UploadFile = File(...),
    current_admin=Depends(require_admin),
):
    """Allow administrators to upload a validated image up to 2 MB."""

    original_extension = Path(file.filename or "").suffix.lower()
    if original_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=422, detail="仅支持 JPG、PNG、WebP 图片")
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=422, detail="图片 Content-Type 不合法")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    normalized, extension = normalize_image(content)

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    (UPLOAD_DIR / filename).write_bytes(normalized)

    return {
        "code": 0,
        "message": "上传成功",
        "data": {"url": f"/uploads/{filename}"},
    }
