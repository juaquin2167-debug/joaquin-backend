from sqlalchemy.orm import Session

from modules.media.crud import has_served_source
from modules.media.models import Video
from modules.system.models import Log
from modules.words.models import Synonym, Word
from services.verb_lemmatizer import normalize_token


def find_word(db: Session, word: str) -> Word | None:
    normalized = normalize_token(word)
    found = db.query(Word).filter(Word.word == normalized).first()
    if found:
        return found
    all_words = db.query(Word).all()
    for w in all_words:
        if normalize_token(w.word) == normalized:
            return w
    return None


def find_synonym(db: Session, synonym: str) -> Synonym | None:
    normalized = normalize_token(synonym)
    found = db.query(Synonym).filter(Synonym.synonym == normalized).first()
    if found:
        return found
    all_synonyms = db.query(Synonym).all()
    for s in all_synonyms:
        if normalize_token(s.synonym) == normalized:
            return s
    return None


def has_video(db: Session, word_id: int) -> bool:
    videos = db.query(Video).filter(Video.word_id == word_id).all()
    return any(has_served_source(video) for video in videos)


def log_missing_words(db: Session, input_text: str, missing_words: list[str]) -> None:
    if missing_words:
        db.add(Log(input_text=input_text, missing_word=", ".join(missing_words)))
