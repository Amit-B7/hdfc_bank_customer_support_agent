import logging
import os
from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
ISSUER = f"{SUPABASE_URL}/auth/v1"

# Public signing keys, fetched once and cached in memory (10 minutes)
jwks_client = jwt.PyJWKClient(
    f"{ISSUER}/.well-known/jwks.json",
    cache_keys=True,
    lifespan=600,
)

# Only used if a token is still signed with the legacy shared secret (HS256)
supabase = create_client(SUPABASE_URL, os.environ["SUPABASE_KEY"])

security = HTTPBearer()


@dataclass(frozen=True)
class CurrentUser:
    id: str
    email: str | None


def _verify_locally(token: str) -> CurrentUser:
    signing_key = jwks_client.get_signing_key_from_jwt(token)
    claims = jwt.decode(
        token,
        signing_key.key,
        algorithms=["ES256", "RS256"],
        audience="authenticated",
        issuer=ISSUER,
        leeway=10,
        options={"require": ["exp", "sub", "aud", "iss"]},
    )
    return CurrentUser(id=claims["sub"], email=claims.get("email"))


def _verify_remotely(token: str) -> CurrentUser:
    logging.warning(
        "HS256 token: verifying over the network. "
        "Switch Supabase to asymmetric JWT signing keys."
    )
    response = supabase.auth.get_user(token)
    if not response or not response.user:
        raise jwt.InvalidTokenError("Unknown user")
    return CurrentUser(id=str(response.user.id), email=response.user.email)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> CurrentUser:
    token = credentials.credentials

    try:
        if jwt.get_unverified_header(token).get("alg") == "HS256":
            return _verify_remotely(token)
        return _verify_locally(token)

    except jwt.PyJWKClientConnectionError as exc:
        logging.exception("Could not fetch Supabase signing keys")
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        ) from exc
