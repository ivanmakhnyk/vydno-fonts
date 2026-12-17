# SPDX-License-Identifier: OFL-1.1
"""Ukrainian forms and Polish diacritics."""
from letters import add, box, join, oval, path, shift, shape

add("Ґ", 560, "M82 0 V720 H441 V839 H548 V617 H197 V0Z")
add("ґ", 452, "M82 0 V532 H336 V638 H438 V436 H191 V0Z")
add("Є", 683, join(path("C"), box(133,320,350,100)))
add("є", 548, join(path("с"), box(120,224,266,91)))
add("И", 735, shift(path("N"),735,sx=-1))
# Keep the full І skeleton. Extra side bearings separate the dots from adjacent marks.
add("Ї", 488, join(shift(path("І"), 15), oval(130,840,60,60), oval(358,840,60,60)))
add("Й", 735, join(path("И"), "M203 890 H291 Q297 833 367 833 Q437 833 443 890 H531 Q519 764 367 764 Q215 764 203 890Z"))
add("й", 624, join(path("и"), "M145 758 H233 Q236 681 312 681 Q388 681 391 758 H479 Q470 604 312 604 Q154 604 145 758Z"))
add("Л", 727, """M14 0 V107 Q104 99 128 210 Q155 329 166 720 H645 V0 H530 V617 H274
    Q262 301 237 186 Q196 -19 14 0Z""")
add("л", 610, """M14 0 V98 Q82 99 104 182 Q125 264 132 532 H528 V0 H419 V437 H234
    Q225 253 207 162 Q175 -11 14 0Z""")
add("м", 738, "M82 0 V532 H218 L371 177 L520 532 H656 V0 H552 V368 L413 62 H326 L186 368 V0Z")
add("П", 720, "M82 0 V720 H638 V0 H523 V617 H197 V0Z")
add("п", 620, "M82 0 V532 H538 V0 H429 V436 H191 V0Z")
add("т", 516, "M20 532 H496 V436 H312 V0 H204 V436 H20Z")
add("У", 671, """M14 720 H145 L355 303 L536 720 H660 L401 151 Q329 -12 184 -12
    Q120 -12 76 8 L97 105 Q137 91 175 91 Q241 91 273 153 L294 195Z""")
add("Ф", 897, join(oval(448,363,404,303) + "-" + oval(448,363,287,201), box(391,-32,114,790)))
add("ф", 778, join(oval(389,266,340,278) + "-" + oval(389,266,229,182), box(335,-208,108,978)))
add("Ц", 761, "M82 720 H197 V103 H523 V720 H638 V103 H739 V-158 H631 V0 H82Z")
add("ц", 656, "M82 532 H191 V96 H429 V532 H538 V96 H635 V-139 H532 V0 H82Z")
add("ч", 588, """M397 532 H506 V0 H397 V193 Q330 163 233 163 Q55 163 55 350 V532
    H164 V370 Q164 260 254 260 Q336 260 397 294Z""")
add("Ш", 978, "M82 720 H197 V103 H432 V720 H546 V103 H781 V720 H896 V0 H82Z")
add("ш", 842, "M82 532 H191 V96 H367 V532 H475 V96 H651 V532 H760 V0 H82Z")
add("Щ", 1019, path("Ш").replace("H896 V0", "H896 V103 H997 V-158 H889 V0"))
add("щ", 878, path("ш").replace("H760 V0", "H760 V96 H857 V-139 H754 V0"))
add("Ь", 656, path("Б").replace("H563 V618 H197", "H197"))
add("ь", 561, """M82 532 H191 V359 H310 Q513 359 513 182 Q513 0 310 0 H82Z
    -M191 268 V91 H299 Q404 91 404 181 Q404 268 299 268Z""")
add("Ю", 1008, join(box(82,0,115,720),box(185,319,169,104),shift(path("О"),268)))
add("ю", 842, join(box(82,0,109,532),box(174,227,144,96),shift(path("о"),230)))
add("Я", 684, shift(path("R"),684,sx=-1))
add("я", 564, """M482 532 V0 H374 V180 H281 L151 0 H22 L173 197 Q47 227 47 356
    Q47 532 254 532Z -M374 442 H264 Q157 442 157 355 Q157 268 264 268 H374Z""")

# Polish marks share the optical centres of their base letters.
for letter, base, cx in zip("ĆŃÓŚŹćńóśź", "CNOSZcnosz", [357,367,370,310,313,282,308,306,256,247]):
    w, contour = shape(base)
    accent = ("M-84 770 L4 887 H146 L4 770Z" if base.isupper()
              else "M-84 606 L10 770 H149 L1 606Z")
    add(letter, w, join(contour, shift(accent,cx)))
for letter, base in (("Ż","Z"), ("ż","z")):
    w, contour = shape(base)
    add(letter,w,join(contour,oval(w//2,833 if base.isupper() else 692,61,61)))
for letter, base, x in (("Ą","A",615), ("ą","a",450), ("Ę","E",520), ("ę","e",386)):
    w, contour = shape(base)
    hook = "M-33 10 Q-160 -52 -160 -127 Q-160 -224 -47 -224 Q1 -224 49 -198 L30 -133 Q-48 -167 -54 -125 Q-60 -70 49 8Z"
    add(letter, w, join(contour,shift(hook,x)))
add("Ł", 590, join(shift(path("L"),32),"M15 265 V370 L405 555 V450Z"))
add("ł", shape("l")[0] + 55, join(shift(path("l"),42),"M12 254 V352 L341 523 V425Z"))
