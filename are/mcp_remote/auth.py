"""Optional API key authentication for remote ARE endpoints."""
from __future__ import annotations

import os
from typing import Annotated

from fastapi import Header, HTTPException, status


def api_key_configured() -> bool:
    return bool(os.environ.get("ARE_API_KEY", "").strip())


def require_api_key(
    x_are_api_key: Annotated[str | None, Header(alias="X-ARE-API-Key")] = None,
    authorization: Annotated[str | None, Header()] = None,
) -> None:
    """Validate ARE_API_KEY when configured via environment."""
    expected = os.environ.get("ARE_API_KEY", "").strip()
    if not expected:
        return

    token = x_are_api_key
    if not token and authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()

    if token != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key. Set X-ARE-API-Key header.",
        )
