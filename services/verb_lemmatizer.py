"""
Lematizador ligero para verbos frecuentes en espanol.

El traductor usa texto normalizado sin tildes para comparar contra PostgreSQL.
"""

from __future__ import annotations

import re
import unicodedata


IRREGULAR_VERBS = {
    "fui": "ir",
    "fue": "ir",
    "fueron": "ir",
    "iba": "ir",
    "iban": "ir",
    "voy": "ir",
    "vas": "ir",
    "va": "ir",
    "vamos": "ir",
    "van": "ir",
    "vine": "venir",
    "vino": "venir",
    "viene": "venir",
    "vienen": "venir",
    "vengo": "venir",
    "tengo": "tener",
    "tiene": "tener",
    "tienen": "tener",
    "tenemos": "tener",
    "tenia": "tener",
    "tenias": "tener",
    "teniamos": "tener",
    "tenian": "tener",
    "tuve": "tener",
    "tuvo": "tener",
    "hago": "hacer",
    "hace": "hacer",
    "hacen": "hacer",
    "hice": "hacer",
    "hizo": "hacer",
    "soy": "ser",
    "eres": "ser",
    "es": "ser",
    "son": "ser",
    "era": "ser",
    "eran": "ser",
    "estoy": "estar",
    "estas": "estar",
    "esta": "estar",
    "estan": "estar",
    "estaba": "estar",
    "estaban": "estar",
    "quiero": "querer",
    "quiere": "querer",
    "quieren": "querer",
    "queria": "querer",
    "salgo": "salir",
    "sale": "salir",
    "salen": "salir",
    "salimos": "salir",
    "sali": "salir",
    "salio": "salir",
    "salieron": "salir",
    "salia": "salir",
    "salian": "salir",
    "puedo": "poder",
    "puede": "poder",
    "pueden": "poder",
    "pude": "poder",
    "doy": "dar",
    "da": "dar",
    "dan": "dar",
    "di": "dar",
    "dio": "dar",
    "digo": "decir",
    "dice": "decir",
    "dicen": "decir",
    "dije": "decir",
    "dijo": "decir",
    "veo": "ver",
    "ves": "ver",
    "ve": "ver",
    "ven": "ver",
    "vi": "ver",
    "vio": "ver",
    "llevo": "llevar",
    "llevas": "llevar",
    "lleva": "llevar",
    "llevan": "llevar",
    "lleve": "llevar",
    "llevaron": "llevar",
    "llevaba": "llevar",
    "llevaban": "llevar",
    "llego": "llegar",
    "llega": "llegar",
    "llegan": "llegar",
    "llegue": "llegar",
    "llegamos": "llegar",
    "llegaron": "llegar",
    "llegaba": "llegar",
    "llegaban": "llegar",
    "vuelvo": "volver",
    "vuelves": "volver",
    "vuelve": "volver",
    "vuelven": "volver",
    "volvemos": "volver",
    "volvi": "volver",
    "volvio": "volver",
    "volvieron": "volver",
    "volvia": "volver",
    "volvian": "volver",
    "traigo": "traer",
    "trae": "traer",
    "traen": "traer",
    "traje": "traer",
    "trajo": "traer",
    "trajeron": "traer",
    "comi": "comer",
    "comio": "comer",
    "comimos": "comer",
    "comieron": "comer",
    "como": "comer",
    "comes": "comer",
    "come": "comer",
    "comen": "comer",
    "trabaje": "trabajar",
    "trabajo": "trabajar",
    "trabaja": "trabajar",
    "trabajan": "trabajar",
    "trabajamos": "trabajar",
    "estudie": "estudiar",
    "estudia": "estudiar",
    "estudian": "estudiar",
    "estudiamos": "estudiar",
    "hablo": "hablar",
    "habla": "hablar",
    "hablan": "hablar",
    "hablamos": "hablar",
    "entiendo": "entender",
    "entiendes": "entender",
    "entiende": "entender",
    "entienden": "entender",
    "entendemos": "entender",
    "entendia": "entender",
    "entendias": "entender",
    "entendian": "entender",
    "enciendo": "encender",
    "enciendes": "encender",
    "enciende": "encender",
    "encienden": "encender",
    "encendemos": "encender",
    "encendia": "encender",
    "encendias": "encender",
    "encendian": "encender",
    "uso": "usar",
    "usas": "usar",
    "usa": "usar",
    "usan": "usar",
    "usamos": "usar",
    "usaba": "usar",
    "usaban": "usar",
    "apago": "apagar",
    "apagas": "apagar",
    "apaga": "apagar",
    "apagan": "apagar",
    "apagamos": "apagar",
    "apagaba": "apagar",
    "apagaban": "apagar",
}

COMMON_VERBS = {
    "amar",
    "apagar",
    "aprender",
    "ayudar",
    "beber",
    "caminar",
    "comer",
    "comprar",
    "correr",
    "dormir",
    "encender",
    "entender",
    "escuchar",
    "escribir",
    "estudiar",
    "hablar",
    "ir",
    "jugar",
    "leer",
    "llegar",
    "llevar",
    "mirar",
    "necesitar",
    "pagar",
    "pedir",
    "preguntar",
    "salir",
    "sentir",
    "ser",
    "estar",
    "tener",
    "tomar",
    "trabajar",
    "traer",
    "usar",
    "venir",
    "ver",
    "vivir",
    "volver",
}


def normalize_token(value: str) -> str:
    value = value.lower().strip()
    value = "".join(
        char for char in unicodedata.normalize("NFD", value) if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"[^a-z0-9]+", "", value)


def remove_accents(value: str) -> str:
    value = value.lower().strip()
    value = "".join(
        char for char in unicodedata.normalize("NFD", value) if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"[^a-z0-9 ]+", "", value)


def lemmatize_verb(word: str) -> str:
    token = normalize_token(word)
    if token in IRREGULAR_VERBS:
        return IRREGULAR_VERBS[token]
    if token in COMMON_VERBS:
        return token

    gerund = _lemmatize_gerund(token)
    if gerund:
        return gerund

    participle = _lemmatize_participle(token)
    if participle:
        return participle

    conjugated = _lemmatize_regular_conjugation(token)
    if conjugated:
        return conjugated

    return token


def lemmatize_phrase(text: str) -> str:
    words = text.split()
    return " ".join(lemmatize_verb(word) for word in words)


def _lemmatize_gerund(token: str) -> str | None:
    if token.endswith("ando") and len(token) > 5:
        return f"{token[:-4]}ar"
    if token.endswith("iendo") and len(token) > 6:
        stem = token[:-5]
        return _best_infinitive(stem, ("er", "ir"))
    return None


def _lemmatize_participle(token: str) -> str | None:
    if token.endswith("ado") and len(token) > 4:
        return f"{token[:-3]}ar"
    if token.endswith("ido") and len(token) > 4:
        stem = token[:-3]
        return _best_infinitive(stem, ("er", "ir"))
    return None


def _lemmatize_regular_conjugation(token: str) -> str | None:
    endings = {
        "ar": (
            "o",
            "as",
            "a",
            "amos",
            "an",
            "e",
            "aste",
            "aron",
            "aba",
            "aban",
            "are",
            "ara",
        ),
        "er": (
            "o",
            "es",
            "e",
            "emos",
            "en",
            "i",
            "iste",
            "ieron",
            "ia",
            "ian",
            "ere",
            "era",
        ),
        "ir": (
            "o",
            "es",
            "e",
            "imos",
            "en",
            "i",
            "iste",
            "ieron",
            "ia",
            "ian",
            "ire",
            "iera",
        ),
    }
    for suffix in sorted({item for group in endings.values() for item in group}, key=len, reverse=True):
        if not token.endswith(suffix) or len(token) <= len(suffix) + 1:
            continue
        stem = token[: -len(suffix)]
        candidates = []
        for infinitive_suffix, suffixes in endings.items():
            if suffix in suffixes:
                candidates.append(f"{stem}{infinitive_suffix}")
        known = [candidate for candidate in candidates if candidate in COMMON_VERBS]
        if known:
            return known[0]
    return None


def _best_infinitive(stem: str, suffixes: tuple[str, ...]) -> str:
    candidates = [f"{stem}{suffix}" for suffix in suffixes]
    for candidate in candidates:
        if candidate in COMMON_VERBS:
            return candidate
    return candidates[0]
