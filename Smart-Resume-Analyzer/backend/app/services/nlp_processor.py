"""
NLTK-backed NLP processor with deterministic offline fallbacks so text analysis
works reliably in both online and sandboxed environments.
"""

from collections import Counter
import math
import os
import re
import nltk
from nltk.stem import WordNetLemmatizer

# Curated fallback English stopwords (merged with NLTK stopwords when available)
_FALLBACK_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "can", "could", "did", "do", "does", "doing",
    "down", "during", "each", "few", "for", "from", "further", "had", "has", "have",
    "having", "he", "her", "here", "hers", "herself", "him", "himself", "his", "how",
    "i", "if", "in", "into", "is", "it", "its", "itself", "just", "me", "more",
    "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "same",
    "she", "should", "so", "some", "such", "than", "that", "the", "their", "theirs",
    "them", "themselves", "then", "there", "these", "they", "this", "those", "through",
    "to", "too", "under", "until", "up", "very", "was", "we", "were", "what", "when",
    "where", "which", "while", "who", "whom", "why", "will", "with", "would", "you",
    "your", "yours", "yourself", "yourselves",
    # Job-posting boilerplate words that carry little semantic matching value
    "job", "role", "position", "candidate", "ideal", "looking", "seeking", "team",
    "company", "work", "working", "experience", "years", "year", "required",
    "requirements", "preferred", "responsibilities", "ability", "strong", "skills",
    "skill", "knowledge", "using", "used", "use", "including", "include", "plus",
    "good", "great", "excellent", "must", "etc", "well", "within", "across",
    "ensure", "support", "help", "build", "building", "develop", "developing",
    "bachelor", "degree", "related", "field", "equivalent", "minimum", "apply",
}

STRONG_ACTION_VERBS = {
    "accelerated", "achieved", "architected", "automated", "built", "configured",
    "consolidated", "created", "debugged", "decreased", "delivered", "deployed",
    "designed", "developed", "devised", "diagnosed", "directed", "eliminated",
    "engineered", "enhanced", "established", "evaluated", "executed", "expanded",
    "implemented", "improved", "increased", "initiated", "integrated", "launched",
    "led", "managed", "mentored", "migrated", "modeled", "modernized", "optimized",
    "orchestrated", "overhauled", "pioneered", "planned", "produced", "programmed",
    "reduced", "refactored", "resolved", "restructured", "scaled", "secured",
    "shipped", "simplified", "solved", "spearheaded", "standardized", "streamlined",
    "structured", "tested", "trained", "transformed", "upgraded", "validated",
}

WEAK_PHRASES = [
    "responsible for",
    "duties included",
    "helped with",
    "worked on",
    "assisted in",
    "tasked with",
]


def _configure_nltk_paths() -> None:
    custom_dir = os.environ.get("NLTK_DATA_DIR")
    if custom_dir and custom_dir not in nltk.data.path:
        nltk.data.path.insert(0, custom_dir)


def get_stopwords() -> set[str]:
    _configure_nltk_paths()
    try:
        from nltk.corpus import stopwords

        return set(stopwords.words("english")) | _FALLBACK_STOPWORDS
    except LookupError:
        return set(_FALLBACK_STOPWORDS)


def tokenize_words(text: str) -> list[str]:
    """Tokenize preserving tech tokens like C++, C#, Node.js, CI/CD, .NET."""
    if not text:
        return []
    _configure_nltk_paths()
    pattern = r"[A-Za-z0-9]+(?:[+#./-][A-Za-z0-9+#]+)*[+#]*"
    return [tok.lower() for tok in re.findall(pattern, text)]


def lemmatize_token(token: str) -> str:
    """Lemmatize using NLTK WordNet when available, otherwise lightweight suffix rules."""
    _configure_nltk_paths()
    if any(ch in token for ch in ("+", "#", "/", ".")):
        return token
    try:
        lemmatizer = WordNetLemmatizer()
        return lemmatizer.lemmatize(token)
    except LookupError:
        if len(token) > 4 and token.endswith("ies"):
            return token[:-3] + "y"
        if len(token) > 4 and token.endswith("ing"):
            return token[:-3]
        if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            return token[:-1]
        return token


def get_wordnet_synonyms(token: str) -> set[str]:
    """Return WordNet lemma synonyms for semantic matching when WordNet corpus is available."""
    _configure_nltk_paths()
    if len(token) < 3 or any(ch in token for ch in ("+", "#", "/", ".")):
        return set()
    try:
        from nltk.corpus import wordnet

        syns: set[str] = set()
        for syn in wordnet.synsets(token)[:3]:
            for lemma in syn.lemmas():
                name = lemma.name().lower().replace("_", " ")
                if " " not in name and len(name) >= 3:
                    syns.add(name)
        return syns
    except LookupError:
        return set()


def compute_cosine_similarity(text_a: str, text_b: str) -> float:
    """
    Compute TF-IDF-weighted cosine similarity (0-100%) between two documents
    over lemmatized non-stopword tokens.
    """
    if not text_a or not text_b:
        return 0.0
    stop_words = get_stopwords()

    def _filtered_lemmas(txt: str) -> Counter:
        toks = [
            lemmatize_token(t.strip(".-/"))
            for t in tokenize_words(txt)
            if len(t.strip(".-/")) >= 2 and t.strip(".-/") not in stop_words and not t.isdigit()
        ]
        return Counter(toks)

    tf_a = _filtered_lemmas(text_a)
    tf_b = _filtered_lemmas(text_b)
    if not tf_a or not tf_b:
        return 0.0

    vocab = set(tf_a.keys()) | set(tf_b.keys())
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0

    for term in vocab:
        df = (1 if term in tf_a else 0) + (1 if term in tf_b else 0)
        idf = math.log((2.0 + 1.0) / (df + 1.0)) + 1.0
        wa = (1.0 + math.log(tf_a[term])) * idf if term in tf_a else 0.0
        wb = (1.0 + math.log(tf_b[term])) * idf if term in tf_b else 0.0
        dot += wa * wb
        norm_a += wa * wa
        norm_b += wb * wb

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return round((dot / (math.sqrt(norm_a) * math.sqrt(norm_b))) * 100.0, 1)


def extract_meaningful_terms(text: str, max_terms: int = 40) -> list[str]:
    """
    Extract salient unigrams and bigrams from text using NLTK-aware filtering.
    """
    if not text:
        return []
    stop_words = get_stopwords()
    tokens = tokenize_words(text)

    filtered: list[str] = []
    for tok in tokens:
        clean = tok.strip(".-/")
        if len(clean) < 2 or clean.isdigit():
            continue
        if clean in stop_words:
            continue
        filtered.append(clean)

    unigram_counts = Counter(filtered)

    bigrams: list[str] = []
    for sentence in re.split(r"[\n.;:!?()]+", text):
        s_tokens = [t.strip(".-/") for t in tokenize_words(sentence)]
        for i in range(len(s_tokens) - 1):
            w1, w2 = s_tokens[i], s_tokens[i + 1]
            if (
                len(w1) >= 2
                and len(w2) >= 2
                and w1 not in stop_words
                and w2 not in stop_words
                and not w1.isdigit()
                and not w2.isdigit()
            ):
                bigrams.append(f"{w1} {w2}")

    bigram_counts = Counter(bigrams)

    ranked: list[str] = []
    seen: set[str] = set()

    for bg, count in bigram_counts.most_common(max_terms):
        if count >= 1 and bg not in seen:
            seen.add(bg)
            ranked.append(bg)

    for ug, _ in unigram_counts.most_common(max_terms * 2):
        if ug not in seen:
            seen.add(ug)
            ranked.append(ug)
        if len(ranked) >= max_terms:
            break

    return ranked[:max_terms]


def analyze_content_quality(normalized_text: str, lines: list[str]) -> dict:
    """
    Measure objective resume content quality indicators:
    - word count & length appropriateness
    - bullet-point structure
    - strong action verbs usage
    - quantified achievements (%, $, numeric impact)
    - weak/passive phrasing occurrences
    """
    lower_text = normalized_text.lower()
    tokens = tokenize_words(lower_text)
    word_count = len(tokens)

    bullet_lines = [line for line in lines if line.startswith("- ")]
    action_verbs_found = sorted(
        {tok for tok in tokens if tok in STRONG_ACTION_VERBS}
    )

    metric_matches = re.findall(
        r"(?:\b\d+(?:\.\d+)?%|\$\s?\d+(?:,\d{3})*(?:\.\d+)?[kKmMbB]?|\b\d+x\b|"
        r"\b(?:increased|reduced|improved|saved|grew|boosted|cut|handled|served|processed)\b"
        r"[^.\n]{0,35}\b\d+(?:,\d{3})*\+?)",
        normalized_text,
        flags=re.IGNORECASE,
    )

    weak_phrases_found = [
        phrase for phrase in WEAK_PHRASES if phrase in lower_text
    ]

    if 250 <= word_count <= 950:
        length_score = 100.0
    elif 150 <= word_count < 250:
        length_score = 70.0
    elif 950 < word_count <= 1300:
        length_score = 80.0
    elif word_count < 150:
        length_score = max(20.0, (word_count / 150.0) * 65.0)
    else:
        length_score = 65.0

    action_score = min(100.0, (len(action_verbs_found) / 6.0) * 100.0)
    metrics_score = min(100.0, (len(metric_matches) / 3.0) * 100.0)
    bullet_score = min(100.0, (len(bullet_lines) / 5.0) * 100.0)
    passive_penalty = min(15.0, len(weak_phrases_found) * 5.0)

    quality_score = max(
        0.0,
        min(
            100.0,
            (
                0.25 * length_score
                + 0.30 * action_score
                + 0.30 * metrics_score
                + 0.15 * bullet_score
            )
            - passive_penalty,
        ),
    )

    return {
        "quality_score": round(quality_score, 1),
        "word_count": word_count,
        "line_count": len(lines),
        "bullet_count": len(bullet_lines),
        "action_verbs_count": len(action_verbs_found),
        "action_verbs_sample": action_verbs_found[:12],
        "quantified_achievements_count": len(metric_matches),
        "weak_phrases_found": weak_phrases_found,
        "length_assessment": (
            "Optimal"
            if 250 <= word_count <= 950
            else ("Too Brief" if word_count < 250 else "Dense / Long")
        ),
    }
