from sqlalchemy.orm import Session

from modules.media.crud import has_served_source
from modules.media.models import Video
from modules.system.models import Log
from modules.words.models import Word


def get_recent_logs(db: Session, limit: int = 50):
    return db.query(Log).order_by(Log.created_at.desc()).limit(limit).all()


def get_counts(db: Session) -> dict:
    videos = db.query(Video).all()
    return {
        "total_words": db.query(Word).count(),
        "total_videos": sum(1 for video in videos if has_served_source(video)),
        "total_searches": db.query(Log).count(),
    }


def get_most_searched(db: Session, limit: int = 10):
    return db.query(Word).order_by(Word.frequency.desc()).limit(limit).all()


def get_all_words(db: Session):
    return db.query(Word).order_by(Word.word).all()


def search_words(db: Session, search: str):
    return db.query(Word).filter(Word.word.ilike(f"%{search}%")).all()


def get_video_for_word(db: Session, word_id: int):
    videos = db.query(Video).filter(Video.word_id == word_id).all()
    for video in videos:
        if has_served_source(video):
            return video
    return None
