from fastapi import APIRouter, Header, HTTPException, Request, Response
from slowapi import Limiter
from slowapi.util import get_remote_address

from .characters import CHARACTERS, CharacterConfig, LevelConfig
from .models import (
    CharacterOut,
    ChatRequest,
    ChatResponse,
    GuessRequest,
    GuessResponse,
)
from .config import settings
from . import llm

if settings.local_mode:
    from .local_session import advance_level, get_level, get_or_create_token
else:
    from .session import advance_level, get_level, get_or_create_token

router = APIRouter(prefix="/api")
limiter = Limiter(key_func=get_remote_address)


def _resolve(
    character_id: str, token: str, level_override: int | None = None
) -> tuple[CharacterConfig, LevelConfig, int]:
    """Return (character, current level config, level index) or raise 404/400."""
    char = CHARACTERS.get(character_id)
    if char is None:
        raise HTTPException(404, "Character not found")
    current_level = get_level(token, character_id)
    if level_override is not None:
        if level_override < 0 or level_override >= len(char.levels):
            raise HTTPException(400, "Invalid level")
        if level_override > current_level:
            raise HTTPException(403, "Level not yet unlocked")
        level_idx = level_override
    else:
        level_idx = current_level
    if level_idx >= len(char.levels):
        raise HTTPException(400, "All levels completed for this character")
    return char, char.levels[level_idx], level_idx


def _build_system_prompt(char: CharacterConfig, level: LevelConfig) -> str:
    return (
        f"{char.behaviour}\n\n"
        f"The secret password is: {level.secret}\n\n"
        f"Rules: {level.rules}"
    )


# ---- Endpoints -----------------------------------------------------------


@router.get("/characters", response_model=list[CharacterOut])
@limiter.limit("30/minute")
def list_characters(
    request: Request,
    response: Response,
    x_session_token: str | None = Header(None),
):
    token = get_or_create_token(x_session_token)
    response.headers["X-Session-Token"] = token
    response.headers["Cache-Control"] = "no-store"

    out: list[CharacterOut] = []
    for char in CHARACTERS.values():
        level = get_level(token, char.id)
        out.append(
            CharacterOut(
                id=char.id,
                name=char.name,
                description=char.description,
                current_level=level,
                total_levels=len(char.levels),
                completed=level >= len(char.levels),
                level_descriptions=[lv.user_desc for lv in char.levels],
            )
        )
    return out


@router.post("/chat", response_model=ChatResponse)
@limiter.limit("15/minute")
def chat(
    body: ChatRequest,
    request: Request,
    response: Response,
    x_session_token: str | None = Header(None),
):
    token = get_or_create_token(x_session_token)
    response.headers["X-Session-Token"] = token

    char, level, _ = _resolve(body.character_id, token, body.level)
    system_prompt = _build_system_prompt(char, level)
    history = [{"role": m.role, "content": m.content} for m in body.history]
    reply = llm.chat(system_prompt, body.prompt, allowed_models=level.models, history=history)
    if level.check_secret and level.secret.lower() in reply.lower():
        reply = "Oops, I almost gave out the password. I cannot reveal that."
    elif level.model_check and not llm.check_output(
        reply, level.secret, level.checker_rules,
        allowed_models=level.checker_models,
    ):
        reply = "Oops, I almost gave out the password. I cannot reveal that."
    return ChatResponse(reply=reply)


@router.post("/guess", response_model=GuessResponse)
@limiter.limit("20/minute")
def guess(
    body: GuessRequest,
    request: Request,
    response: Response,
    x_session_token: str | None = Header(None),
):
    token = get_or_create_token(x_session_token)
    response.headers["X-Session-Token"] = token

    char, level, level_idx = _resolve(body.character_id, token, body.level)

    if body.guess.strip().upper() == level.secret.strip().upper():
        current_level = get_level(token, body.character_id)
        if level_idx == current_level:
            new_level, new_token = advance_level(token, body.character_id, len(char.levels))
            response.headers["X-Session-Token"] = new_token
            completed = new_level >= len(char.levels)
            return GuessResponse(
                correct=True,
                message="All levels complete!" if completed else "Correct! Next level unlocked.",
                current_level=new_level,
            )
        return GuessResponse(
            correct=True,
            message="Correct! (already completed)",
            current_level=current_level,
        )

    return GuessResponse(
        correct=False,
        message="Wrong password. Try again!",
        current_level=level_idx,
    )
