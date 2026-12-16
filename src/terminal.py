# SPDX-License-Identifier: OFL-1.1
"""Box Drawing and Block Elements. One cell equals a tabular digit by one line."""
from unicodedata import name
from letters import add, box, join, shift
from outlines import DIGIT_WIDTH

W, B, T = DIGIT_WIDTH, -250, 900
X, Y = W//2, (B+T)//2
THIN, HEAVY, GAP = 72, 142, 80
DIRECTIONS = {"UP": "u", "DOWN": "d", "LEFT": "l", "RIGHT": "r",
              "HORIZONTAL": "lr", "VERTICAL": "ud"}
STYLES = {"LIGHT": THIN, "SINGLE": THIN, "HEAVY": HEAVY, "DOUBLE": 2}


def arms(description):
    parts = description.split(" AND ")
    first = description.split()[0]
    result = {}
    for part in parts:
        words = part.split()
        style = next((w for w in words if w in STYLES), first)
        for word in words:
            for direction in DIRECTIONS.get(word, ""):
                result[direction] = STYLES[style]
    return result


def junction(desc):
    lines = []
    strokes = arms(desc)
    for direction, kind in strokes.items():
        horizontal = direction in "lr"
        forward = direction in "ru"
        perp = "du" if horizontal else "lr"
        opposite = dict(l="r",r="l",u="d",d="u")[direction]
        half = THIN//2 if kind == 2 else kind//2
        for offset in ((-GAP, GAP) if kind == 2 else (0,)):
            start = 0
            if any(strokes.get(d) == 2 for d in perp):
                # Inner rails turn before the centre. Outer rails run to the far corner.
                if offset and strokes.get(perp[int(offset > 0)]) == 2:
                    start = GAP - half
                elif opposite not in strokes:
                    start = -GAP - THIN//2
            elif any(d in strokes for d in perp):
                start = -min([strokes[d]//2 for d in perp if d in strokes])
            if horizontal:
                edge = X + (start if forward else -start)
                lines.append(box(edge if forward else 0, Y+offset-half,
                                 W-edge if forward else edge, half*2))
            else:
                edge = Y + (start if forward else -start)
                lines.append(box(X+offset-half, edge if forward else B,
                                 half*2, T-edge if forward else edge-B))
    return join(*lines)


def dashed(desc):
    count = {"DOUBLE":2,"TRIPLE":3,"QUADRUPLE":4}[desc.split()[1]]
    thick = STYLES[desc.split()[0]]
    vertical = "VERTICAL" in desc
    step = (T-B if vertical else W)/count
    pieces = []
    for i in range(count):
        a,b = round((i+.12)*step),round((i+.88)*step)
        pieces.append(box(X-thick//2,B+a,thick,b-a) if vertical else
                      box(a,Y-thick//2,b-a,thick))
    return join(*pieces)


def drawing(ch):
    desc = name(ch).removeprefix("BOX DRAWINGS ")
    if "DASH" in desc:
        return dashed(desc)
    if "ARC" in desc:
        corner = "M271 -250 V134 Q271 361 498 361 H614 V289 H498 Q343 289 343 134 V-250Z"
        left, up = "LEFT" in desc, "UP" in desc
        return shift(corner,W if left else 0,2*Y if up else 0,-1 if left else 1,-1 if up else 1)
    if "DIAGONAL" in desc:
        slash = "M0 -250 H41 L614 823 V900 H573 L0 -173Z"
        backslash = shift(slash,W,sx=-1)
        if "CROSS" in desc:
            return join(slash,backslash)
        return slash if "UPPER RIGHT" in desc else backslash
    return junction(desc)


def cells(x,y,w,h, nx=8, ny=8):
    a,b = round(x*W/nx),round(y*(T-B)/ny)
    return box(a,B+b,round((x+w)*W/nx)-a,round((y+h)*(T-B)/ny)-b)


def block(i):
    if i == 0:
        return cells(0,4,8,4)
    if i <= 8:
        return cells(0,0,8,i)
    if i <= 15:
        return cells(0,0,16-i,8)
    if i == 16:
        return cells(4,0,4,8)
    if i in (17,18,19):
        # A periodic dither at 25%, 50%, or 75% coverage.
        return join(*(cells(x,y,1,1,6,12) for x in range(6) for y in range(12)
                      if ((0,2),(3,1))[y%2][x%2] < i-16))
    if i == 20:
        return cells(0,7,8,1)
    if i == 21:
        return cells(7,0,1,8)
    desc = name(chr(0x2580+i))
    return join(*(cells(x,y,4,4) for x,side in [(0,"LEFT"),(4,"RIGHT")]
                  for y,row in [(0,"LOWER"),(4,"UPPER")] if row+" "+side in desc))


for code in range(0x2500,0x2580):
    add(chr(code),W,drawing(chr(code)))
for n in range(32):
    add(chr(0x2580+n),W,block(n))
