from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, Text

from databaseurl import Base


class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    input_text = Column(Text)
    missing_word = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
