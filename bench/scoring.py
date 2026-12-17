"""Shared OCR scoring policy. Preserve the actual text and strict scores."""
UKRAINIAN_EQUIVALENTS = str.maketrans("Ґґ", "Гг")


def score_text(group, text):
    if group in ("ukr", "ukr-check"):
        return text.translate(UKRAINIAN_EQUIVALENTS)
    return text


def accepted(group, expected, read):
    return int(score_text(group, expected) == score_text(group, read))
