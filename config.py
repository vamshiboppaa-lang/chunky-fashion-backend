"""
Basic config + admin authentication.

For a single-store-owner app, a simple shared secret key is enough -
no need for a full login system unless you want one later.

Change ADMIN_API_KEY below (or set it as an environment variable)
before you put this online.
"""

import os
from fastapi import Header, HTTPException, status

ADMIN_API_KEY = os.environ.get("CHUNKY_ADMIN_KEY", "change-this-secret-key")


def require_admin(x_admin_key: str = Header(..., alias="X-Admin-Key")):
    """
    Protects admin-only routes (managing products, viewing all orders).
    The admin app/dashboard must send header:  X-Admin-Key: <your key>
    """
    if x_admin_key != ADMIN_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin key",
        )
    return True
