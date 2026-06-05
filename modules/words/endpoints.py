from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from databaseurl import get_db
from modules.auth.models import User
from modules.security.security import get_current_user
from modules.words import crud
from modules.words.pydantic import PhraseValidationResponse, SearchRequest, WordResponse
from services.lsc_translator import translate_text_to_lsc
from services.phrase_validator import SpacyPhraseValidator


router = APIRouter(tags=["words"])
phrase_validator = None
try:
    phrase_validator = SpacyPhraseValidator()
except Exception as e:
    print(f"Validador de frases no disponible: {e}")


@router.post("/search", response_model=List[WordResponse])
def search_words(
    request: SearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    text = request.text.lower().strip()
    results, missing_words = translate_text_to_lsc(text, db)
    crud.log_missing_words(db, text, missing_words)
    db.commit()
    return results


@router.post("/validate-phrase", response_model=PhraseValidationResponse)
def validate_phrase_endpoint(
    request: SearchRequest,
    current_user: User = Depends(get_current_user),
):
    if not phrase_validator:
        return {"valid": True, "message": "Validador no disponible, todas las frases son aceptadas"}
    words = request.text.lower().strip().split()
    return phrase_validator.validate_phrase(words)
