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
    "Currency": "$€£¥¢₴₽₹₿¤ƒ",
    "Mathematics": "+−=±×÷<>≤≥≠≈∞√∑∏∫π∆∂∇∈∉∅∩∪∧∨¬∓≡∝∕⁄½¼¾¹²³",
    "Arrows": "←↑→↓↔↕↖↗↘↙⇐⇒⇔",
    "Western Latin": pairs(ascii_uppercase) + "".join(map(chr, range(0xC0,0x100))).replace("×","").replace("÷","") + "ŒœŠšŸŽžẞ" + pairs("ŴŶẀẂẄỲ"),
    "Latin-1 Supplement": "".join(map(chr, range(0xA0,0x100))),
    "Latin Extended-A": "".join(map(chr, range(0x100,0x180))),
    "Box drawing": "".join(map(chr,range(0x2500,0x2580))),
    "Block elements": "".join(map(chr,range(0x2580,0x25A0))),
    "Interface": "▲△▼▽◀◁▶▷◆◇■□●○◉◎◌◐◑★☆✓✔✕✖☐☑☒⚙⚡⏻⌂☰⏸⏹⏺⏩⏪⏭⏮",
    "Keyboard": "⌘⌥⇧⌫⏎⎋⇥⇤⇪␣",
    "Games": "♔♕♖♗♘♙♚♛♜♝♞♟♥♡♦♢♣♠",
    "Greek variables": "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρσςτυφχψω",
    "Indices": "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎",
    "Programming": "!<>=-+&|?:*/.",
}
GROUPS["Mathematics"] += "∀∃∄∛∜∮∬∭⊂⊃⊆⊇⊕⊖⊗⊘⊙∴∵∠⊥∥≪≫≃≅≢∗⋅⋯⋮⋱⋰"
REPERTOIRE = set("".join(GROUPS.values()))
