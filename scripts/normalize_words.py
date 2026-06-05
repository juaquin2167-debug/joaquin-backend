from databaseurl import SessionLocal
from modules.words.models import Synonym, Word
from modules.media.models import Video
from services.verb_lemmatizer import remove_accents


def main():
    db = SessionLocal()

    print("Normalizando palabras (quitando tildes)...")
    words = db.query(Word).all()
    for w in words:
        normalized = remove_accents(w.word)
        if w.word != normalized:
            print(f"  '{w.word}' -> '{normalized}'")
            w.word = normalized
    db.commit()
    print(f"  {len(words)} palabras procesadas")

    print("\nNormalizando sinonimos (quitando tildes)...")
    synonyms = db.query(Synonym).all()
    for s in synonyms:
        normalized = remove_accents(s.synonym)
        if s.synonym != normalized:
            print(f"  '{s.synonym}' -> '{normalized}'")
            s.synonym = normalized
    db.commit()
    print(f"  {len(synonyms)} sinonimos procesados")

    print("\nActualizando nombres de archivos de videos (sin tilde)...")
    videos = db.query(Video).all()
    for v in videos:
        if v.word_id:
            word = db.query(Word).filter(Word.id == v.word_id).first()
            if word:
                expected = f"{remove_accents(word.word)}.webm"
                if v.file_name and v.file_name != expected:
                    print(f"  Video [{v.id}] word='{word.word}': file_name '{v.file_name}' -> '{expected}'")
                    v.file_name = expected
    db.commit()
    print(f"  {len(videos)} videos procesados")

    db.close()
    print("\nListo.")


if __name__ == "__main__":
    main()
