"""Entry point: python -m are.mcp_remote"""
from __future__ import annotations

import os

import uvicorn


def main() -> None:
    host = os.environ.get("ARE_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", os.environ.get("ARE_PORT", "8080")))
    uvicorn.run(
        "are.mcp_remote.app:app",
        host=host,
        port=port,
        reload=os.environ.get("ARE_RELOAD", "").lower() in ("1", "true", "yes"),
    )


if __name__ == "__main__":
    main()
