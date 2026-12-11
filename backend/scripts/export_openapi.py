"""Export the current FastAPI schema for Apifox/Postman import."""

from __future__ import annotations

import json
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from main import app


output_path = REPO_DIR / "docs" / "api" / "pet-shop-openapi.json"
output_path.write_text(
    json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
print(f"OpenAPI exported to {output_path}")
