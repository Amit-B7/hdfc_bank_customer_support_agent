import os

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        response = supabase.auth.get_user(token)

    except Exception as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        ) from exc

    if not response.user:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication"
        )

    return response.user
