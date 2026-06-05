from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import spacy
from sqlalchemy.orm import Session

from modules.words import crud
from modules.words.models import Word
from services.verb_lemmatizer import lemmatize_verb, normalize_token


_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("es_core_news_sm")
    return _nlp


class Role(str, Enum):
    TIME = "time"
    SUBJECT = "subject"
    VERB = "verb"
    OBJECT = "object"
    PLACE = "place"
    MODIFIER = "modifier"
    NEGATION = "negation"
    QUESTION = "question"
    CONNECTOR = "connector"
    IGNORED = "ignored"


class ClauseType(str, Enum):
    DECLARATIVE = "declarative"
    QUESTION = "question"
    NEGATIVE = "negative"
    CAUSAL = "causal"
    CONTRAST = "contrast"
    CONDITIONAL = "conditional"


@dataclass
class MorphToken:
    text: str
    lemma: str
    pos: str
    role: Role
    index: int


@dataclass
class Segment:
    raw_tokens: list[str]
    start_index: int
    clause_type: ClauseType = ClauseType.DECLARATIVE
    connector: str | None = None
    nmm: str | None = None


@dataclass
class SemanticClause:
    clause_type: ClauseType
    connector: str | None
    nmm: str | None = None
    time: list[MorphToken] = field(default_factory=list)
    subject: list[MorphToken] = field(default_factory=list)
    verbs: list[MorphToken] = field(default_factory=list)
    objects: list[MorphToken] = field(default_factory=list)
    places: list[MorphToken] = field(default_factory=list)
    modifiers: list[MorphToken] = field(default_factory=list)
    negation: list[MorphToken] = field(default_factory=list)
    questions: list[MorphToken] = field(default_factory=list)


@dataclass
class GlossToken:
    text: str
    original: str
    source_index: int
    lookup: str | None = None
    word: Word | None = None
    is_synonym: bool = False


@dataclass
class DiscourseContext:
    referents: dict[str, str] = field(default_factory=dict)
    next_locus_index: int = 0
    last_subject_locus: str | None = None

    def locus_for(self, token: str) -> str:
        if token in self.referents:
            return self.referents[token]
        locus = chr(ord("a") + self.next_locus_index)
        self.next_locus_index += 1
        self.referents[token] = locus
        return locus

    def existing_locus(self, token: str) -> str | None:
        return self.referents.get(token)


ARTICLES = {"el", "la", "los", "las", "un", "una", "unos", "unas", "lo"}
PREPOSITIONS = {
    "a",
    "al",
    "ante",
    "bajo",
    "con",
    "contra",
    "de",
    "del",
    "desde",
    "durante",
    "en",
    "entre",
    "hacia",
    "hasta",
    "para",
    "por",
    "segun",
    "sin",
    "sobre",
    "tras",
    "mediante",
}
CONJUNCTIONS = {"y", "e", "o", "u"}
POSSESSIVES = {"mi", "mis", "mio", "mia", "tus", "tuyo", "tuya", "su", "sus"}
AUXILIARIES = {
    "ser",
    "estar",
    "haber",
    "he",
    "has",
    "ha",
    "hemos",
    "han",
    "soy",
    "eres",
    "es",
    "son",
    "estoy",
    "estas",
    "esta",
    "estan",
    "estaba",
    "estaban",
}
PRONOUNS = {"yo", "tu", "usted", "el", "ella", "nosotros", "nosotras", "ustedes", "ellos", "ellas"}
OBJECT_PRONOUNS = {"me", "te", "nos"}
PRONOUN_GLOSSES = {"me": "yo", "te": "tu", "nos": "nosotros"}
PRONOUN_DISPLAYS = {"me": "ME", "te": "TE", "nos": "NOS"}
ANIMATE_REFERENTS = {
    "hermano",
    "hermana",
    "mama",
    "papa",
    "madre",
    "padre",
    "nino",
    "nina",
    "persona",
    "profesor",
    "profesora",
    "estudiante",
    "amigo",
    "amiga",
}
ACTION_LEMMAS = {
    "amar",
    "apagar",
    "aprender",
    "ayudar",
    "beber",
    "caminar",
    "comer",
    "comprar",
    "correr",
    "dar",
    "decir",
    "dormir",
    "encender",
    "entender",
    "escuchar",
    "escribir",
    "estar",
    "estudiar",
    "hablar",
    "hacer",
    "ir",
    "jugar",
    "leer",
    "llegar",
    "llevar",
    "mirar",
    "necesitar",
    "pagar",
    "pedir",
    "poder",
    "preguntar",
    "querer",
    "salir",
    "sentir",
    "ser",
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
TIME_WORDS = {
    "ayer",
    "hoy",
    "manana",
    "ahora",
    "antes",
    "despues",
    "luego",
    "siempre",
    "tarde",
    "temprano",
    "noche",
    "dia",
    "semana",
    "mes",
    "ano",
    "lunes",
    "martes",
    "miercoles",
    "jueves",
    "viernes",
    "sabado",
    "domingo",
}
QUESTION_WORDS = {"que", "quien", "quienes", "donde", "cuando", "como", "cuanto", "cuantos", "cual", "cuales"}
NEGATION_WORDS = {"no", "nunca", "jamas", "nadie", "ninguno", "ninguna", "nada", "tampoco"}
LOCATION_WORDS = {
    "casa",
    "colegio",
    "escuela",
    "oficina",
    "universidad",
    "trabajo",
    "parque",
    "hospital",
    "ciudad",
    "barrio",
    "tienda",
    "calle",
    "salon",
    "habitacion",
    "bano",
    "bogota",
    "colombia",
}
STATE_WORDS = {
    "cansado",
    "cansada",
    "enfermo",
    "enferma",
    "enojado",
    "feliz",
    "triste",
    "frio",
    "caliente",
    "bien",
    "mal",
}
CONNECTORS = {
    "porque": (None, ClauseType.CAUSAL, "NMM[CAUSAL:CEJA-FRUNCIDA]"),
    "por eso": (None, ClauseType.CAUSAL, "NMM[CAUSAL:CEJA-FRUNCIDA]"),
    "pero": ("pero", ClauseType.CONTRAST, None),
    "aunque": ("pero", ClauseType.CONTRAST, None),
    "si": ("si", ClauseType.CONDITIONAL, "NMM[CONDICIONAL:CEJAS-ARRIBA]"),
    "entonces": (None, ClauseType.CAUSAL, None),
}

def translate_text_to_lsc(text: str, db: Session) -> tuple[list[dict], list[str]]:
    tokens = tokenize(text)
    segments = segment_text(tokens)
    resolver_cache: dict[str, tuple[Word | None, bool]] = {}
    glosses: list[GlossToken] = []
    context = DiscourseContext()

    for segment in segments:
        morph_tokens = analyze_morphosyntax(segment)
        semantic_clause = build_semantic_clause(segment, morph_tokens)
        glosses.extend(generate_lsc_gloss(semantic_clause, context))

    resolved_glosses = resolve_glosses(glosses, db, resolver_cache)
    missing = [
        gloss.text
        for gloss in resolved_glosses
        if gloss.lookup and not gloss.word and not is_grammar_token(gloss.lookup)
    ]
    response = build_response(resolved_glosses, db)
    return response, unique_list(missing)


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for token in _get_nlp()(text.lower()):
        if token.text in {".", ",", ";", ":", "?", "!"}:
            tokens.append(token.text)
            continue
        normalized = normalize_token(token.text)
        if normalized:
            tokens.append(normalized)
    return tokens


def segment_text(tokens: list[str]) -> list[Segment]:
    segments: list[Segment] = []
    current: list[str] = []
    start_index = 0
    pending_type = ClauseType.DECLARATIVE
    pending_connector: str | None = None
    pending_nmm: str | None = None

    index = 0
    while index < len(tokens):
        token = tokens[index]
        two_word = " ".join(tokens[index : index + 2])
        connector_key = two_word if two_word in CONNECTORS else token

        if token in {".", ",", ";", ":", "?", "!"}:
            clause_type = ClauseType.QUESTION if token == "?" else pending_type
            add_segment(segments, current, start_index, clause_type, pending_connector, pending_nmm)
            current = []
            pending_type = ClauseType.DECLARATIVE
            pending_connector = None
            pending_nmm = None
            start_index = index + 1
            index += 1
            continue

        if current and connector_key in CONNECTORS:
            add_segment(segments, current, start_index, pending_type, pending_connector, pending_nmm)
            connector_gloss, clause_type, nmm = CONNECTORS[connector_key]
            current = []
            pending_type = clause_type
            pending_connector = connector_gloss
            pending_nmm = nmm
            start_index = index + (2 if connector_key == two_word else 1)
            index = start_index
            continue

        if token in {"y", "e"} and should_split_action_conjunction(current, tokens[index + 1 :]):
            add_segment(segments, current, start_index, pending_type, pending_connector, pending_nmm)
            current = []
            pending_type = ClauseType.DECLARATIVE
            pending_connector = None
            pending_nmm = None
            start_index = index + 1
            index += 1
            continue

        current.append(token)
        index += 1

    add_segment(segments, current, start_index, pending_type, pending_connector, pending_nmm)
    return segments


def should_split_action_conjunction(left_tokens: list[str], right_tokens: list[str]) -> bool:
    if not left_tokens:
        return False
    right_clause = []
    for token in right_tokens:
        if token in {".", ",", ";", ":", "?", "!"} or token in CONNECTORS:
            break
        right_clause.append(token)
    return has_action(left_tokens) and has_action(right_clause)


def has_action(tokens: list[str]) -> bool:
    return any(is_action_token(token) for token in tokens)


def is_action_token(token: str) -> bool:
    lemma = lemmatize_verb(token)
    return lemma in ACTION_LEMMAS


def add_segment(
    segments: list[Segment],
    raw_tokens: list[str],
    start_index: int,
    clause_type: ClauseType,
    connector: str | None,
    nmm: str | None,
) -> None:
    if raw_tokens:
        segments.append(Segment(raw_tokens, start_index, clause_type, connector, nmm))


def analyze_morphosyntax(segment: Segment) -> list[MorphToken]:
    morph_tokens = []
    doc = _get_nlp()(" ".join(segment.raw_tokens))
    for offset, spacy_token in enumerate(doc):
        token = normalize_token(spacy_token.text)
        if not token:
            continue
        lemma = lemmatize_verb(token)
        morph_tokens.append(
            MorphToken(
                text=token,
                lemma=lemma,
                pos=spacy_token.pos_,
                role=classify_role(token, lemma, spacy_token.pos_),
                index=segment.start_index + offset,
            )
        )
    return morph_tokens


def classify_role(token: str, lemma: str, pos: str) -> Role:
    if token in ARTICLES or token in PREPOSITIONS or token in CONJUNCTIONS or (token in POSSESSIVES and pos == "DET"):
        return Role.IGNORED
    if token in TIME_WORDS:
        return Role.TIME
    if token in QUESTION_WORDS:
        return Role.QUESTION
    if token in NEGATION_WORDS:
        return Role.NEGATION
    if state_gloss(token):
        return Role.OBJECT
    if token in OBJECT_PRONOUNS:
        return Role.OBJECT
    if token in PRONOUNS:
        return Role.SUBJECT
    if token in LOCATION_WORDS and pos != "VERB":
        return Role.PLACE
    if lemma in ACTION_LEMMAS and lemma not in {"ser", "estar"}:
        return Role.VERB
    if lemma in AUXILIARIES or pos == "AUX":
        return Role.IGNORED
    if lemma != token or pos == "VERB":
        return Role.VERB
    if pos in {"ADJ", "ADV"}:
        return Role.MODIFIER
    return Role.OBJECT


def build_semantic_clause(segment: Segment, tokens: list[MorphToken]) -> SemanticClause:
    clause = SemanticClause(segment.clause_type, segment.connector, segment.nmm)
    if any(token.role == Role.QUESTION for token in tokens):
        clause.clause_type = ClauseType.QUESTION
    if any(token.role == Role.NEGATION for token in tokens):
        clause.clause_type = ClauseType.NEGATIVE

    for token in tokens:
        if token.role == Role.TIME:
            clause.time.append(token)
        elif token.role == Role.SUBJECT:
            clause.subject.append(token)
        elif token.role == Role.VERB:
            clause.verbs.append(token)
        elif token.role == Role.PLACE:
            clause.places.append(token)
        elif token.role == Role.MODIFIER:
            clause.modifiers.append(token)
        elif token.role == Role.NEGATION:
            clause.negation.append(token)
        elif token.role == Role.QUESTION:
            clause.questions.append(token)
        elif token.role == Role.OBJECT:
            clause.objects.append(token)

    promote_preverbal_subject(clause)
    promote_state_without_verb(clause)
    return clause


def promote_preverbal_subject(clause: SemanticClause) -> None:
    if clause.subject or not clause.verbs:
        return
    first_verb_index = min(token.index for token in clause.verbs)
    for token in list(clause.objects):
        if token.index < first_verb_index and token.text not in OBJECT_PRONOUNS:
            clause.objects.remove(token)
            token.role = Role.SUBJECT
            clause.subject.append(token)
            return


def promote_state_without_verb(clause: SemanticClause) -> None:
    if clause.verbs or not clause.objects:
        return
    for token in list(clause.objects):
        if state_gloss(token.text):
            clause.objects.remove(token)
            clause.modifiers.insert(0, token)


def generate_lsc_gloss(clause: SemanticClause, context: DiscourseContext | None = None) -> list[GlossToken]:
    context = context or DiscourseContext()
    glosses: list[GlossToken] = []
    if clause.nmm:
        glosses.append(GlossToken(clause.nmm, clause.nmm, -1, None))
    if clause.connector:
        glosses.append(make_gloss(clause.connector, clause.connector, -1))

    animate_objects = [token for token in clause.objects if is_animate_object(token)]
    inanimate_objects = [token for token in clause.objects if not is_animate_object(token)]

    # Convencion tipo Johnston: ID-gloss visible en mayuscula, limites de
    # clausula con ||, y anotacion de loci/direccionalidad sin afectar lookup.
    append_group(glosses, clause.time)
    append_referents(glosses, clause.subject, context)
    append_objects(glosses, animate_objects, context)
    append_group(glosses, clause.places)
    append_objects(glosses, inanimate_objects, context)
    append_group(glosses, clause.modifiers)
    append_verbs(glosses, clause, context)
    append_group(glosses, clause.negation)
    append_group(glosses, clause.questions)
    glosses.append(GlossToken("||", "||", -1, None))
    return glosses


def is_animate_object(token: MorphToken) -> bool:
    return token.pos == "PROPN" or gloss_text_for_token(token) in ANIMATE_REFERENTS or token.text in OBJECT_PRONOUNS


def append_group(glosses: list[GlossToken], tokens: list[MorphToken], use_lemma: bool = False) -> None:
    for token in tokens:
        text = gloss_text_for_token(token, use_lemma)
        for candidate in [text, *singular_candidates(text)]:
            glosses.append(make_gloss(candidate, token.text, token.index))
            break


def append_referents(glosses: list[GlossToken], tokens: list[MorphToken], context: DiscourseContext) -> None:
    for token in tokens:
        text = gloss_text_for_token(token)
        locus = context.locus_for(text)
        context.last_subject_locus = locus
        glosses.append(make_gloss(text, token.text, token.index, display=f"{to_id_gloss(text)}[{locus}]"))


def append_objects(glosses: list[GlossToken], tokens: list[MorphToken], context: DiscourseContext) -> None:
    for token in tokens:
        text = gloss_text_for_token(token)
        if token.text in OBJECT_PRONOUNS:
            glosses.append(make_gloss(text, token.text, token.index, display=PRONOUN_DISPLAYS[token.text]))
            continue
        if text in ANIMATE_REFERENTS or token.pos == "PROPN":
            locus = context.locus_for(text)
            glosses.append(make_gloss(text, token.text, token.index, display=f"{to_id_gloss(text)}[{locus}]"))
            continue
        append_group(glosses, [token])


def append_verbs(glosses: list[GlossToken], clause: SemanticClause, context: DiscourseContext) -> None:
    source = first_locus(clause.subject, context)
    if not source:
        source = context.last_subject_locus
    for token in clause.verbs:
        lemma = gloss_text_for_token(token, use_lemma=True)
        display = to_id_gloss(lemma)
        if lemma in {"llevar", "dar", "ir", "venir", "ayudar", "preguntar"}:
            if lemma in {"ir", "venir"}:
                target_tokens = [*clause.places, *clause.objects]
            elif lemma == "llevar":
                target_tokens = [*clause.objects, *clause.places]
            else:
                target_tokens = [*clause.objects, *clause.places]
            target = first_locus(target_tokens, context)
            if source and target:
                display = f"{display}:{source}>{target}"
        glosses.append(make_gloss(lemma, token.text, token.index, display=display))


def first_locus(tokens: list[MorphToken], context: DiscourseContext) -> str | None:
    for token in tokens:
        text = gloss_text_for_token(token)
        if token.text == "nos":
            return context.existing_locus("yo") or context.locus_for("nosotros")
        if token.text == "me":
            return context.existing_locus("yo") or context.locus_for("yo")
        if token.text == "te":
            return context.existing_locus("tu") or context.locus_for("tu")
        if token.role in {Role.SUBJECT, Role.OBJECT, Role.PLACE}:
            return context.locus_for(text)
    return None


def make_gloss(value: str, original: str, source_index: int, display: str | None = None) -> GlossToken:
    return GlossToken(display or to_id_gloss(value), original, source_index, value)


def to_id_gloss(value: str) -> str:
    return value.replace(" ", "-").upper()


def gloss_text_for_token(token: MorphToken, use_lemma: bool = False) -> str:
    if token.text in PRONOUN_GLOSSES:
        return PRONOUN_GLOSSES[token.text]
    state = state_gloss(token.text)
    if state:
        return state
    return token.lemma if use_lemma else token.text


def state_gloss(token: str) -> str | None:
    if token in STATE_WORDS:
        return token
    for candidate in singular_candidates(token):
        if candidate in STATE_WORDS:
            return candidate
    return None


def resolve_glosses(
    glosses: list[GlossToken],
    db: Session,
    resolver_cache: dict[str, tuple[Word | None, bool]],
) -> list[GlossToken]:
    resolved: list[GlossToken] = []

    for gloss in glosses:
        if not gloss.lookup:
            resolved.append(gloss)
            continue
        lookup_values = unique_list([gloss.lookup, *singular_candidates(gloss.lookup)])
        for value in lookup_values:
            word, is_synonym = resolve_word(value, db, resolver_cache)
            if word:
                resolved.append(
                    GlossToken(gloss.text, gloss.original, gloss.source_index, gloss.lookup, word, is_synonym)
                )
                break
        else:
            resolved.append(gloss)

    return resolved


def resolve_word(
    value: str,
    db: Session,
    resolver_cache: dict[str, tuple[Word | None, bool]],
) -> tuple[Word | None, bool]:
    if value in resolver_cache:
        return resolver_cache[value]
    word = crud.find_word(db, value)
    if word:
        resolver_cache[value] = (word, False)
        return resolver_cache[value]
    synonym = crud.find_synonym(db, value)
    if synonym and synonym.word:
        resolver_cache[value] = (synonym.word, True)
        return resolver_cache[value]
    resolver_cache[value] = (None, False)
    return resolver_cache[value]


def build_response(glosses: list[GlossToken], db: Session) -> list[dict]:
    response: list[dict] = []
    seen: set[tuple[int, str]] = set()
    for gloss in glosses:
        word_text = gloss.text
        key = (gloss.source_index, word_text)
        if key in seen:
            continue
        seen.add(key)
        if gloss.word:
            gloss.word.frequency += 1
        response.append(
            {
                "id": gloss.word.id if gloss.word else None,
                "word": word_text,
                "has_video": crud.has_video(db, gloss.word.id) if gloss.word else False,
                "is_synonym": gloss.is_synonym,
                "original_word": gloss.original if gloss.original != word_text else None,
            }
        )
    return response


def singular_candidates(token: str) -> list[str]:
    candidates = []
    if token.endswith("ces") and len(token) > 4:
        candidates.append(f"{token[:-3]}z")
    if token.endswith("es") and len(token) > 4:
        candidates.append(token[:-2])
    if token.endswith("s") and len(token) > 3:
        candidates.append(token[:-1])
    return candidates


def is_grammar_token(token: str) -> bool:
    return token in ARTICLES or token in PREPOSITIONS or token in CONJUNCTIONS or token in AUXILIARIES


def unique_list(values: list[str]) -> list[str]:
    result = []
    for value in values:
        if value and value not in result:
            result.append(value)
    return result
