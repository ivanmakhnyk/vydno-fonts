"""The declared release repertoire. Shared letters belong to multiple groups."""
from string import ascii_uppercase, digits, punctuation


def pairs(upper):
    return "".join(ch + ch.lower() for ch in upper)


GROUPS = {
    "Ukrainian": pairs("АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ"),
    "English": pairs(ascii_uppercase),
    "Polish": pairs("AĄBCĆDEĘFGHIJKLŁMNŃOÓPRSŚTUWYZŹŻ"),
    "Digits": digits,
    "ASCII punctuation": " " + punctuation,
    "Typography": "\u00a0\u202fʼ‘’‚“”„«»‹›‐‑–—…·•№§¶†‡©®™°′″‰",
    "Currency": "$€£¥¢₴₽₹₿",
    "Mathematics": "+−=±×÷<>≤≥≠≈∞√∑∏∫π∆∂∇∈∉∅∩∪∧∨¬∓≡∝∕⁄½¼¾¹²³",
    "Arrows": "←↑→↓↔↕↖↗↘↙⇐⇒⇔",
}
REPERTOIRE = set("".join(GROUPS.values()))
