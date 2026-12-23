"""
Sentiment Analysis module for Zera Desk AI / TeleAssist.

Mirrors the paper's design: sentiment labels (positive / neutral / negative)
with a confidence score, and negative sentiment above a 0.8 threshold
triggers escalation to the Complaint Agent.

Implementation note: the paper specifies cardiffnlp/twitter-xlm-roberta-base
for production use. That model requires downloading ~1GB of weights from
Hugging Face Hub. This module instead uses a bilingual (English + Tamil)
lexicon + rule-based scorer, which is fully offline and dependency-light
while preserving the same interface and escalation threshold. Swapping in
a real transformer model only requires replacing `analyze()` below -- see
README.md "Upgrading sentiment analysis".
"""
import re

NEGATIVE_WORDS_EN = {
    "angry", "furious", "frustrated", "frustrating", "terrible", "awful",
    "horrible", "worst", "useless", "pathetic", "disgusted", "disgusting",
    "unacceptable", "waste", "hate", "annoyed", "annoying", "disappointed",
    "disappointing", "ridiculous", "cheated", "scam", "fraud", "complain",
    "complaint", "cancel", "cancelling", "refund", "never", "nobody",
    "still not", "not working", "not resolved", "sick of", "tired of",
    "fed up", "unhappy", "poor service", "bad service", "rude",
}

POSITIVE_WORDS_EN = {
    "thank", "thanks", "great", "good", "excellent", "awesome", "happy",
    "satisfied", "appreciate", "helpful", "nice", "perfect", "wonderful",
    "amazing", "love", "pleased", "resolved", "fast",
}

# Romanized / Tamil-script cues for negative sentiment
NEGATIVE_WORDS_TA = {
    "கோபம", "கோபமாக", "விரக்தி", "மோசமான", "மோசம்", "பயனற்ற",
    "ஏற்றுக்கொள்ள", "ரத்து", "வருத்தம்", "சலிப்பு", "மோசடி", "புகார்",
}

POSITIVE_WORDS_TA = {
    "நன்றி", "சிறந்த", "மகிழ்ச்சி", "திருப்தி", "அருமை",
}

INTENSIFIERS = {"very", "extremely", "really", "so", "totally", "absolutely", "seriously"}

EXCLAMATION_BOOST = 0.08
INTENSIFIER_BOOST = 0.10


def analyze(text: str) -> dict:
    """
    Returns: {"label": "positive"|"neutral"|"negative", "score": float 0..1}
    `score` is the model's confidence in the assigned label, matching the
    paper's reporting format (confidence scores logged per interaction).
    """
    if not text or not text.strip():
        return {"label": "neutral", "score": 0.5}

    lowered = text.lower()
    tokens = re.findall(r"[\w']+|[\u0B80-\u0BFF]+", lowered)
    token_set = set(tokens)

    neg_hits = sum(1 for w in NEGATIVE_WORDS_EN if w in lowered)
    neg_hits += sum(1 for w in NEGATIVE_WORDS_TA if w in text)
    pos_hits = sum(1 for w in POSITIVE_WORDS_EN if w in lowered)
    pos_hits += sum(1 for w in POSITIVE_WORDS_TA if w in text)

    intensifier_hits = len(token_set & INTENSIFIERS)
    exclamations = text.count("!")

    # Base score construction: start neutral, shift by evidence.
    if neg_hits == 0 and pos_hits == 0:
        return {"label": "neutral", "score": 0.55}

    if neg_hits > pos_hits:
        score = 0.55 + min(0.35, neg_hits * 0.14)
        score += min(0.15, intensifier_hits * INTENSIFIER_BOOST)
        score += min(0.15, exclamations * EXCLAMATION_BOOST)
        score = min(0.99, score)
        return {"label": "negative", "score": round(score, 2)}

    if pos_hits > neg_hits:
        score = 0.55 + min(0.35, pos_hits * 0.14)
        score = min(0.97, score)
        return {"label": "positive", "score": round(score, 2)}

    return {"label": "neutral", "score": 0.5}


ESCALATION_THRESHOLD = 0.8


def should_escalate(sentiment_result: dict) -> bool:
    return sentiment_result["label"] == "negative" and sentiment_result["score"] >= ESCALATION_THRESHOLD
