from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select

from app.api.deps import DbDep, UserDep
from app.core.config import get_settings
from app.core.dates import local_today
from app.core.security import create_session_token, hash_password, verify_password
from app.models import User
from app.schemas.core import LoginIn, MePatch, RegisterIn, UserOut
from app.services.targets import DEFAULT_TARGETS, set_targets

router = APIRouter(tags=["auth"])


def _set_session(response: Response, user: User) -> None:
    settings = get_settings()
    response.set_cookie(
        settings.session_cookie_name,
        create_session_token(user.id),
        max_age=settings.session_days * 86400,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterIn, response: Response, db: DbDep) -> User:
    email = body.email.lower()
    if await db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with that email already exists")
    user = User(
        email=email,
        password_hash=hash_password(body.password),
        display_name=body.display_name.strip(),
        timezone=body.timezone,
        theme=body.theme,
        appearance=body.appearance,
    )
    db.add(user)
    await db.flush()
    await set_targets(db, user.id, DEFAULT_TARGETS, local_today(user.timezone))
    await db.commit()
    _set_session(response, user)
    return user


@router.post("/auth/login", response_model=UserOut)
async def login(body: LoginIn, response: Response, db: DbDep) -> User:
    user = await db.scalar(select(User).where(User.email == body.email.lower()))
    if not verify_password(user.password_hash if user else None, body.password) or user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email or password is incorrect")
    _set_session(response, user)
    return user


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> None:
    response.delete_cookie(get_settings().session_cookie_name, path="/")


@router.get("/auth/me", response_model=UserOut)
async def me(user: UserDep) -> User:
    return user


@router.patch("/me", response_model=UserOut)
async def update_me(body: MePatch, user: UserDep, db: DbDep) -> User:
    for field, value in body.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(user, field, value.strip() if field == "display_name" else value)
    await db.commit()
    return user
