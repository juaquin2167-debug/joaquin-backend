"""
Validador de frases en espanol usando spaCy.

Requisitos:
    pip install spacy
    python -m spacy download es_core_news_sm
"""

from __future__ import annotations

import spacy


_nlp = None

CONTENT_POS = {"NOUN", "PROPN", "VERB", "ADJ", "ADV", "NUM", "PRON"}
FUNCTION_POS = {"DET", "ADP", "CCONJ", "SCONJ", "PUNCT", "SPACE"}

LSC_VALID_WORDS = {
    "ayer",
    "hoy",
    "manana",
    "tarde",
    "noche",
    "antes",
    "despues",
    "no",
    "nunca",
    "donde",
    "cuando",
    "como",
    "quien",
    "que",
}


def _get_nlp():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("es_core_news_sm")
    return _nlp


class SpacyPhraseValidator:
    def __init__(self):
        self.nlp = _get_nlp()

    def validate_phrase(self, words: list[str]) -> dict:
        if not words:
            return {"valid": False, "message": "Frase vacia", "category": "vacia", "pos_tags": None}

        text = " ".join(words)
        doc = self.nlp(text)

        pos_tags = [(token.text, token.pos_, token.lemma_) for token in doc]
        tags = [token.pos_ for token in doc]

        has_lsc_word = any(word.lower() in LSC_VALID_WORDS for word in words)
        content_tokens = [token for token in doc if token.pos_ in CONTENT_POS]
        function_only = all(token.pos_ in FUNCTION_POS for token in doc)

        if function_only and not has_lsc_word:
            return {
                "valid": False,
                "message": "Solo contiene articulos, preposiciones o conjunciones",
                "category": "solo_gramatical",
                "pos_tags": pos_tags,
            }

        if not content_tokens and not has_lsc_word:
            return {
                "valid": False,
                "message": "No contiene palabras con contenido",
                "category": "sin_contenido",
                "pos_tags": pos_tags,
            }

        return {
            "valid": True,
            "message": "Frase aceptada",
            "category": _categorize(tags),
            "pos_tags": pos_tags,
        }


def _categorize(tags: list[str]) -> str:
    has_verb = "VERB" in tags
    has_noun = "NOUN" in tags or "PROPN" in tags
    has_adj = "ADJ" in tags

    if has_verb and has_noun:
        return "sustantivo_verbo"
    if has_noun and has_adj:
        return "sustantivo_adjetivo"
    if has_verb:
        return "solo_verbo"
    if has_noun:
        return "solo_sustantivo"
    return "general"
