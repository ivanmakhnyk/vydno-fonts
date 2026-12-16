# SPDX-License-Identifier: OFL-1.1
"""Monochrome UI, keyboard and game symbols."""
from math import cos, sin, tau
from letters import add, box, join, oval, path, shift
from symbols import ring

W = 840


def icon(ch, contour):
    add(ch,W,contour)


def poly(points):
    return "M" + "L".join(f"{round(x)} {round(y)}" for x,y in points) + "Z"


def radial(n, radii, x=420, y=323):
    return poly((x+cos(tau*i/n-tau/4)*radii[i%len(radii)],
                 y-sin(tau*i/n-tau/4)*radii[i%len(radii)]) for i in range(n))


def inset(contour, factor=.59, x=420, y=323):
    return contour + "-" + shift(contour, x*(1-factor), y*(1-factor), factor, factor)


def centre_flip(contour):
    return shift(contour,W,646,-1,-1)


for pair,shape in [
    ("▲△","M420 677L802 9H38Z"), ("▶▷","M128 684L763 323L128 -38Z"),
    ("◆◇","M420 693L797 323L420 -47L43 323Z"),
    ("■□",box(99,2,642,642)), ("●○",oval(420,323,336,336)),
    ("★☆",radial(10,[398,169]))]:
    icon(pair[0],shape)
    icon(pair[1],inset(shape,.51 if pair[0]=="★" else .70))
for ch, src in zip("▼▽◀◁","▲△▶▷"):
    icon(ch,centre_flip(path(src)))
icon("◉",join(path("○"),oval(420,323,148,148)))
icon("◎",join(ring(420,323,336,336,66),ring(420,323,170,170,67)))
icon("◌",join(*(oval(round(420+285*cos(i*tau/12)),round(323+285*sin(i*tau/12)),42,42)
                for i in range(12))))
icon("◐",join(ring(420,323,336,336,58),"M420 -13 Q84 -13 84 323 Q84 659 420 659Z"))
icon("◑",centre_flip(path("◐")))
icon("✓","M63 319L139 392L326 206L706 637L783 567L331 48Z")
icon("✔","M35 313L151 427L325 251L684 664L809 556L332 3Z")
icon("✕",shift(path("×"),1,-91,1.35,1.35))
icon("✖","M92 528L213 649L420 442L627 649L748 528L541 321L748 114L627 -7L420 200L213 -7L92 114L299 321Z")
icon("☐",path("□"))
icon("☑",join(inset(path("■"),.78),shift(path("✓"),179,129,.57,.57)))
icon("☒",join(inset(path("■"),.78),shift(path("✕"),170,128,.6,.6)))
icon("⚙",radial(32,[300,377,377,300])+"-"+oval(420,323,153,153))
icon("⚡","M457 739H709L490 414H703L215 -106L342 238H131Z")
icon("⏻",join("""M242 626 L293 532 Q154 443 154 288 Q154 36 420 36 Q686 36 686 288
    Q686 443 547 532 L598 626 Q790 515 790 288 Q790 -65 420 -65 Q50 -65 50 288 Q50 515 242 626Z""",
    box(365,270,110,458)))
icon("⌂","M57 352L420 681L783 352L720 280L683 312V-17H157V312L120 280Z -M250 395V74H590V395L420 548Z")
icon("⌘","""M215 490 Q55 490 55 606 Q55 746 197 746 Q338 746 338 588 V490 H502 V588
    Q502 746 643 746 Q785 746 785 606 Q785 490 625 490 H590 V156 H625 Q785 156 785 40
    Q785 -100 643 -100 Q502 -100 502 58 V156 H338 V58 Q338 -100 197 -100 Q55 -100 55 40
    Q55 156 215 156 H250 V490Z -M338 406V240H502V406Z
    -M250 574V603Q250 666 197 666Q141 666 141 612Q141 574 207 574Z
    -M590 574H633Q699 574 699 612Q699 666 643 666Q590 666 590 603Z
    -M250 72H207Q141 72 141 34Q141 -20 197 -20Q250 -20 250 43Z
    -M590 72V43Q590 -20 643 -20Q699 -20 699 34Q699 72 633 72Z""")
icon("⌥",join("M43 634H291L584 109H797V12H528L234 537H43Z",box(491,537,306,97)))
icon("⇧","M420 714L815 300H610V-64H230V300H25Z -M420 581L604 383H518V22H322V383H236Z")
icon("⌫",join("""M22 323 L240 602 H810 V44 H240Z -M132 323L284 126H724V520H284Z""",
    shift(path("✕"),284,171,.47,.47)))
icon("⏎","M28 257L301 523L373 449L223 302H683V623H787V204H223L373 57L301 -17Z")
icon("⎋",join("""M365 628 Q775 677 775 295 Q775 -45 434 -45 Q90 -45 90 284
    Q90 362 121 427 L212 384 Q190 345 190 288 Q190 52 434 52 Q675 52 675 295
    Q675 561 365 527Z""","M39 712H326V625H192L466 351L400 285L126 560V425H39Z"))
icon("⇥",join(shift(path("→"),-12,9,.85,1),box(733,11,81,621)))
icon("⇤",shift(path("⇥"),840,sx=-1))
icon("⇪",join(shift(path("⇧"),0,162,1,.8),box(230,-31,380,84)))
icon("␣","M60 252H148V116H692V252H780V22H60Z")
icon("⏸",join(box(179,5,170,635),box(491,5,170,635)))
icon("⏹",path("■"))
icon("⏺",path("●"))
icon("⏩",join(shift(path("▶"),-23,60,.55,.81),shift(path("▶"),363,60,.55,.81)))
icon("⏪",centre_flip(path("⏩")))
icon("⏭",join(shift(path("▶"),34,35,.79,.9),box(676,0,94,646)))
icon("⏮",centre_flip(path("⏭")))
icon("☰",join(*(box(96,y,648,86) for y in (70,280,490))))
icon("♥","M420 -39L136 250Q7 450 103 598Q243 737 420 548Q597 737 737 598Q833 450 704 250Z")
icon("♡",inset(path("♥"),.67))
icon("♦","M420 707L730 323L420 -61L110 323Z")
icon("♢",inset(path("♦")))
icon("♠","M420 690L126 378Q9 210 113 88Q227 -3 371 141L294 -48H546L469 141Q613 -3 727 88Q831 210 714 378Z")
icon("♣",join(oval(420,508,184,184),oval(238,273,184,184),oval(602,273,184,184),
              "M378 360H462Q456 116 561 -41H279Q384 116 378 360Z"))

# Distinct outlines and counters for the light and dark chess pieces.
foot = box(114,-57,612,78)
for light, dark, body, hole, detail in [
    ("♔","♚","M174 48H666L596 212Q834 583 473 521H367Q6 583 244 212Z",
     "M271 129H569L518 235Q702 494 453 432H387Q138 494 322 235Z",
     join(box(380,476,80,293),box(291,601,258,73))),
    ("♕","♛","M178 48H662L752 569L559 381L420 711L281 381L88 569Z",
     "M251 130H589L638 342L526 232L420 486L314 232L202 342Z",
     join(oval(88,569,54,54),oval(420,711,54,54),oval(752,569,54,54))),
    ("♖","♜","M165 48H675L594 183V425L704 483V704H565V596H489V704H351V596H275V704H136V483L246 425V183Z",
     "M302 130H538L511 175V460L608 512H232L329 460V175Z",""),
    ("♗","♝","M135 48H705L530 211Q715 350 566 545L436 406L385 455L522 605L420 726Q51 379 310 211Z",
     "M326 128H514L415 224Q570 318 538 412L435 305L301 442Q249 328 408 224Z",""),
    ("♘","♞","M181 48H719Q636 170 676 359Q705 595 385 652L290 747L257 585L57 323L157 222L344 303Q197 195 181 48Z",
     "M287 128H595Q560 247 591 368Q605 515 341 577L168 333L183 317L463 439Q472 291 287 128Z",""),
    ("♙","♟","M173 48H667Q514 208 508 346Q681 427 578 606Q420 782 262 606Q159 427 332 346Q326 208 173 48Z",
     "M328 127H512Q433 235 433 404Q559 443 513 550Q420 674 327 550Q281 443 407 404Q407 235 328 127Z","")
]:
    extras = join(foot,detail) if detail else foot
    icon(light,join(body+"-"+hole,extras))
    icon(dark,join(body,extras))
