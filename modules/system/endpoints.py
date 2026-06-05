from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from databaseurl import get_db
from modules.auth.models import User
from modules.security.security import get_current_user
from modules.system import crud
from modules.system.pydantic import LogResponse


router = APIRouter(tags=["system"])


@router.get("/logs", response_model=List[LogResponse])
def get_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return crud.get_recent_logs(db, limit)


@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    counts = crud.get_counts(db)
    most_searched = crud.get_most_searched(db)
    return {
        **counts,
        "most_searched": [{"word": w.word, "frequency": w.frequency} for w in most_searched],
    }


@router.get("/debug")
def debug_database(
    search: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    counts = crud.get_counts(db)
    result = {
        "total_words": counts["total_words"],
        "total_videos": counts["total_videos"],
        "all_words": [],
    }
    words = crud.get_all_words(db)
    for word in words:
        video = crud.get_video_for_word(db, word.id)
        video_info = None
        if video:
            video_info = {
                "file_name": video.file_name,
                "file_path": video.file_path,
                "file_size": video.file_size,
                "has_url": bool(video.file_path),
            }
        result["all_words"].append(
            {
                "id": word.id,
                "word": word.word,
                "frequency": word.frequency,
                "has_video": video is not None,
                "video_info": video_info,
            }
        )
    if search:
        result["search_term"] = search
        result["search_results"] = []
        search_words = crud.search_words(db, search)
        for word in search_words:
            video = crud.get_video_for_word(db, word.id)
            result["search_results"].append({"id": word.id, "word": word.word, "has_video": video is not None})
    return result
