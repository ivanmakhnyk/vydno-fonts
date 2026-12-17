# SPDX-License-Identifier: OFL-1.1
"""Precomposed European letters in native Vydno coordinates."""
import unicodedata as ud
from letters import GLYPHS, add, box, join, oval, path, shape, shift
from symbols import ring

add("¡",304,shift(path("!"),304,542,-1,-1))
add("¿",524,shift(path("?"),524,532,-1,-1))
add("¤",634,join(ring(317,335,220,220,87),
    "M26 552L91 617L213 495L148 430Z", "M421 495L543 617L608 552L486 430Z",
    "M26 118L91 53L213 175L148 240Z","M421 175L543 53L608 118L486 240Z"))
add("¦",292,join(box(98,386,96,398),box(98,-200,96,398)))
add("\u00ad",*shape("-"))
add("ª",406,shift(path("a"),0,351,.69,.69))
add("º",425,shift(path("o"),0,351,.69,.69))
add("µ",629,join(path("u"),box(79,-208,109,490)))
add("Æ",940,"""M6 0 L416 720 H886 V618 H534 V422 H844 V322 H534 V102 H902 V0 H419 V181 H234 L131 0Z
    -M288 282 H419 V522Z""")
add("æ",917,"""M76 473 Q161 544 292 544 Q407 544 457 461 Q515 544 639 544
    Q872 544 872 285 V232 H490 Q509 82 655 82 Q742 82 807 138 L855 61
    Q779 -12 650 -12 Q514 -12 442 85 Q366 -12 220 -12 Q46 -12 46 149 Q46 325 315 325
    H382 V347 Q382 451 282 451 Q200 451 119 394Z
    -M383 242 H315 Q156 242 156 155 Q156 79 246 79 Q326 79 401 156 Q387 192 383 242Z
    -M491 313 H764 Q758 452 632 452 Q508 452 491 313Z""")
add("ÐĐ",759,join(shift(path("D"),17),box(9,314,359,94)))
add("ð",613,"""M108 704 L177 782 Q563 571 563 279 Q563 -12 306 -12
    Q50 -12 50 240 Q50 491 280 491 Q363 491 412 442 Q350 562 108 704Z
    -M306 399 Q161 399 161 240 Q161 84 306 84 Q452 84 452 240 Q452 399 306 399Z
    +M151 570 L451 800 L498 742 L199 510Z""")
add("Ø",740,join(path("O"),"M44 -31 L607 766 H698 L133 -31Z"))
add("ø",612,join(path("o"),"M38 -36 L487 573 H574 L125 -36Z"))
add("Þ",645,join(shift(path("P"),0,23,1,.75),box(82,0,115,720)))
add("þ",627,join(path("p"),box(82,362,109,408)))
add("ß",637,"""M78 0 V542 Q78 782 313 782 Q530 782 530 592 Q530 509 421 409
    Q588 326 588 178 Q588 -12 380 -12 Q306 -12 256 11 L273 103 Q319 85 367 85
    Q476 85 476 177 Q476 277 304 366 V440 Q421 531 421 590 Q421 685 309 685
    Q187 685 187 539 V0Z""")
add("ẞ",717,"""M82 0 V478 Q82 720 338 720 H608 V638 L449 443 Q665 365 665 192
    Q665 -12 429 -12 Q341 -12 278 18 L302 117 Q357 91 424 91 Q548 91 548 189
    Q548 303 315 375 V446 L462 619 H345 Q197 619 197 473 V0Z""")
add("Ħ",720,join(path("H"),box(14,539,692,80)))
add("ħ",614,join(path("h"),box(15,601,332,76)))
add("ı",273,box(82,0,109,532))
add("Ĳ",976,join(path("I"),shift(path("J"),458)))
add("ĳ",583,join(path("i"),shift(path("j"),273)))
add("ĸ",*shape("к"))
add("Ŀ",567,join(path("L"),oval(400,370,66,66)))
add("ŀ",472,join(path("l"),oval(363,330,66,66)))
add("ŉ",778,join(path("’"),shift(path("n"),164)))
add("Ŋ",735,join(path("N"),"M541 67H653 V-16 Q653 -213 468 -213 H407 V-115 H445 Q541 -115 541 -5Z"))
add("ŋ",614,join(path("n"),"M426 71H535 V-37 Q535 -213 360 -213 H311 V-119 H344 Q426 -119 426 -31Z"))
add("Œ",992,"""M942 720 V618 H593 V422 H901 V322 H593 V102 H955 V0 H375
    Q54 0 54 360 Q54 720 375 720Z -M478 617 H385 Q172 617 172 360 Q172 103 385 103 H478Z""")
add("œ",972,"""M599 232 Q613 82 763 82 Q845 82 917 138 L966 61 Q880 -12 756 -12
    Q621 -12 545 85 Q472 -12 330 -12 Q50 -12 50 266 Q50 544 330 544 Q468 544 544 444
    Q607 544 744 544 Q969 544 969 280 V232Z -M599 313 H862 Q854 452 742 452 Q615 452 599 313Z
    -M319 448 Q161 448 161 266 Q161 84 319 84 Q485 84 485 266 Q485 448 319 448Z""")
add("Ŧ",626,join(path("T"),box(112,291,402,83)))
add("ŧ",410,join(path("t"),box(25,236,351,78)))
add("ſ",375,"M97 0 V584 Q97 782 286 782 Q331 782 369 769 L352 678 Q327 686 296 686 Q206 686 206 581 V0Z")
add("đ",716,join(path("d"),box(307,603,401,78)))
add("ƒ",486,join("M36 -103 Q139 -137 155 -21 L213 574 Q234 793 477 755 L461 664 Q335 691 323 570 L262 -42 Q242 -246 20 -198Z",box(60,396,350,93)))

# Marks sit above the x-height or cap line. Small i and j lose their dots.
def mark(kind, high):
    m = {
        0x300: "M-151 160 H-19 L83 0 H-6Z",
        0x301: "M-83 0 L19 160 H151 L6 0Z",
        0x302: "M-183 0 L-55 154 H55 L183 0 H69 L0 82 L-69 0Z",
        0x303: """M-179 20 Q-158 157 -60 157 Q-29 157 19 124 Q86 76 103 155 L180 134
            Q159 -3 61 -3 Q31 -3 -20 31 Q-86 78 -103 0Z""",
        0x304: box(-155,24,310,85),
        0x306: "M-163 153 H-82 Q-76 74 0 74 Q76 74 82 153 H163 Q152 -2 0 -2 Q-152 -2 -163 153Z",
        0x307: oval(0,68,61,61),
        0x308: join(oval(-103,68,58,58),oval(103,68,58,58)),
        0x30a: ring(0,106,120,106,52),
        0x30b: join("M-196 0 L-125 164 H-17 L-110 0Z","M35 0 L106 164 H214 L121 0Z"),
        0x30c: "M-183 154 L-55 0 H55 L183 154 H69 L0 72 L-69 154Z",
    }[kind]
    if high:
        if kind == 0x30a:
            return ring(0,820,113,80,42)
        return shift(m,0,761,1,.83)
    return shift(m,0,603)


for ch, kind in zip("¨¯´", (0x308,0x304,0x301)):
    add(ch,420,shift(mark(kind,False),210))
cedilla = "M-38 12 H41 L8 -49 Q92 -55 92 -128 Q92 -232 -95 -204 L-85 -143 Q13 -158 13 -125 Q13 -99 -75 -108Z"
add("¸",360,shift(cedilla,180))
ogonek = "M-33 10 Q-160 -52 -160 -127 Q-160 -224 -47 -224 Q1 -224 49 -198 L30 -133 Q-48 -167 -54 -125 Q-60 -70 49 8Z"

for ch in map(chr,[*range(192,384),0x1e80,0x1e81,0x1e82,0x1e83,0x1e84,0x1e85,0x1ef2,0x1ef3]):
    if any(ch in key for key in GLYPHS):
        continue
    base, accent = ud.normalize("NFD", ch)
    kind = ord(accent)
    width, body = shape(base)
    if base in "ij" and kind != 0x328:
        body = body.split("+")[0]
    cx = width//2
    if kind == 0x327:
        accent_path = shift(cedilla, cx)
        if base == "g":
            accent_path = "M337 794 H423 L361 604 H233Z"
    elif kind == 0x328:
        anchors = {"A":615, "E":520, "e":386, "I":331, "i":168, "u":552}
        accent_path = shift(ogonek, anchors.get(base, cx+76))
        if base == "a":
            # Start directly below the right stem, clear of the bowl.
            accent_path = """M415 10 H509 V-18 Q417 -81 417 -126
                Q417 -167 511 -133 L530 -198 Q491 -222 435 -222
                Q336 -222 336 -135 Q336 -82 415 -28Z"""
    elif kind == 0x30c and base in "dltL":
        px = {"d":620,"l":256,"t":340,"L":270}[base]
        accent_path = shift("M0 770 H112 L57 561 H-16Z",px, 42 if base == "t" else 0)
        width = max(width,px+129)
    else:
        if base in "ij":
            width = 392
            body = shift(body,60)
            cx = 196 if base=="i" else 203
        if base in "klh":
            cx = 158 if base == 'l' else 194
        accent_path = shift(mark(kind,base.isupper() or base in "klh"),cx)
    add(ch,width,join(body,accent_path))
