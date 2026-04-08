from typing import Literal

from pydantic import BaseModel


# -- Requests --

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    character_id: str
    prompt: str
    level: int | None = None
    history: list[ChatMessage] = []


class GuessRequest(BaseModel):
    character_id: str
    guess: str
    level: int | None = None


# -- Responses --

class LevelInfo(BaseModel):
    level: int
    total_levels: int


class CharacterOut(BaseModel):
    id: str
    name: str
    description: str
    current_level: int
    total_levels: int
    completed: bool
    level_descriptions: list[str]


class ChatResponse(BaseModel):
    reply: str


class GuessResponse(BaseModel):
    correct: bool
    message: str
    current_level: int
