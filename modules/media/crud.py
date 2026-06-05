from sqlalchemy.orm import Session

from modules.media.models import Video


def has_served_source(video: Video | None) -> bool:
    if not video:
        return False
    return bool(video.file_path and video.file_path.startswith(("http://", "https://")))


def get_video_by_word_id(db: Session, word_id: int) -> Video | None:
    videos = db.query(Video).filter(Video.word_id == word_id).all()
    for video in videos:
        if has_served_source(video):
            return video
    return None
