from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from databaseurl import Base


class Word(Base):
    __tablename__ = "words"

    id = Column(Integer, primary_key=True, index=True)
    word = Column(Text, unique=True, nullable=False, index=True)
    frequency = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    videos = relationship("Video", back_populates="word", cascade="all, delete")
    synonyms = relationship("Synonym", back_populates="word", cascade="all, delete")


class Synonym(Base):
    __tablename__ = "synonyms"
    __table_args__ = (UniqueConstraint("synonym", "word_id", name="uq_synonym_word"),)

    id = Column(Integer, primary_key=True, index=True)
    synonym = Column(Text, nullable=False, index=True)
    word_id = Column(Integer, ForeignKey("words.id", ondelete="CASCADE"), nullable=False, index=True)

    word = relationship("Word", back_populates="synonyms")
