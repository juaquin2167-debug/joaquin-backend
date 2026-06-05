from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    input_text: str
    missing_word: str
    created_at: datetime
