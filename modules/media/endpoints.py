from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from databaseurl import get_db
from modules.auth.models import User
from modules.media.crud import get_video_by_word_id
from modules.security.security import get_current_user


router = APIRouter(tags=["media"])


def is_http_url(value: str | None) -> bool:
    if not value:
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


@router.get("/video/{word_id}")
def get_video(
    word_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    video = get_video_by_word_id(db, word_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video no encontrado")

    if not is_http_url(video.file_path):
        raise HTTPException(status_code=404, detail="Video no encontrado en Supabase Storage")

    return RedirectResponse(url=video.file_path, status_code=302)
