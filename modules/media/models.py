from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from databaseurl import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    word_id = Column(Integer, ForeignKey("words.id", ondelete="CASCADE"), nullable=False, index=True)
    file_path = Column(Text, nullable=True)
    file_name = Column(String(255), nullable=True)
    mime_type = Column(String(50), nullable=True)
    file_size = Column(Integer, nullable=True)
    duration_seconds = Column(Numeric(5, 2))
    created_at = Column(DateTime, default=datetime.utcnow)

    word = relationship("Word", back_populates="videos")
