from pydantic import BaseModel


class VideoInfo(BaseModel):
    id: int
    word: str
    file_name: str
    mime_type: str
