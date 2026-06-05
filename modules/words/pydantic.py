from typing import Optional

from pydantic import BaseModel


class SearchRequest(BaseModel):
    text: str


class WordResponse(BaseModel):
    id: Optional[int] = None
    word: str
    has_video: bool
    is_synonym: bool = False
    original_word: Optional[str] = None


class PhraseValidationResponse(BaseModel):
    valid: bool
    message: str
    category: str = None
    suggestion: str = None
