"""Pair classes in design units. Expand precomposed Latin letters by base."""
from unicodedata import normalize

# Keep each first-side class disjoint. Shared Latin/Cyrillic outlines are
# deduplicated after mapping to glyph names.
RULES = [
    ("AА", "VY", -100), ("AА", "TТW", -82), ("AА", "У", -45),
    ("AА", "vwyут", -42),
    ("V", "AА", -100), ("W", "AА", -82),
    ("V", "aceoаеос", -40), ("W", "aceoаеос", -40),
    ("Y", "AА", -100), ("Y", "aceoаеос", -65),
    ("LŁ", "TТVYW", -88),
    ("TТГ", "AА", -82), ("TТГ", "aceoаеос", -65),
    ("TТГ", "yу", -56), ("TТГ", "pр", -54),
    ("У", "AА", -70), ("У", "д", -56),
    ("У", "аеєзолсря", -46), ("У", "вгґжикмнптухцчшщью", -30),
    ("PР", "AА", -46),
    *((first, ".,", -72) for first in ("TТГ", "У", "PР", "V", "W", "Y")),
    ("2", "/", 28),
]


def classes(first, second, cmap):
    def names(group):
        return sorted({name for cp, name in cmap.items()
                       if normalize("NFD", chr(cp))[0] in group})
    return names(first), names(second)


def kerning(cmap):
    rules = {}
    for first, second, value in RULES:
        left, right = classes(first, second, cmap)
        rules.setdefault(first, []).append(f"pos [{' '.join(left)}] [{' '.join(right)}] {value};")
    # Isolate first-side groups so overlapping second classes cannot
    # shadow later pairs with implicit zero adjustments.
    return "\n".join(f"lookup K{i} {{ {' '.join(rows)} }} K{i};"
                     for i, rows in enumerate(rules.values()))
