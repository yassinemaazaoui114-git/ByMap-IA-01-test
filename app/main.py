"""The API. Start it with: uvicorn app.main:app"""
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.cascade import Moderator
from app.data import load_dataset, split


@asynccontextmanager
async def start(app):
    # The model is trained when the API starts: it takes about a second and no model file is needed
    train, _ = split(load_dataset())
    app.state.moderator = Moderator(train["text"], train["label"])
    yield


app = FastAPI(title="ByMap moderation test", lifespan=start)


class Post(BaseModel):
    text: str = Field(min_length=1, max_length=2000, pattern=r"\S")


class Decision(BaseModel):
    label: Literal["acceptable", "insulting", "scam", "spam"]
    score: float
    decided_by: Literal["rules", "model", "human_review"]
    reason: str
    needs_review: bool


@app.post("/moderate/text")
def moderate_text(post: Post) -> Decision:
    return app.state.moderator.moderate(post.text)
