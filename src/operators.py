# SPDX-License-Identifier: OFL-1.1
"""Discretionary operator forms. Preserve the advance of the original sequence."""
from letters import box, join, path, shape, shift
from outlines import oval

TOKENS = ("===", "!==", "<->", "!=", "==", "<=", ">=", "=>", "->", "<-",
          "::", "++", "--", "&&", "||", "??", "?.", "**", "//", "/*", "*/")


def operator(token):
    width = sum(shape(c)[0] for c in token)
    cx = width//2
    if token in ("==", "===", "!=", "!=="):
        heights = (200,415) if len(token)==2 else (117,307,497)
        mark = join(*(box(83,y-42,width-166,84) for y in heights))
        if token.startswith("!"):
            mark = join(mark, shift("M-243 -48L138 664H243L-138 -48Z",cx))
    elif token in ("->","<-","=>","<->"):
        head = "M0 308L308 615L377 545L138 308L377 71L308 1Z"
        mark = box(63,261,width-126,94)
        if token == "=>":
            mark = join(box(63,184,width-282,84),box(63,348,width-282,84))
        if token.startswith("<"):
            mark = join(mark, shift(head,54))
        if token.endswith(">"):
            mark = join(mark, shift(head,width-54,0,-1,1))
    elif token in (">=", "<="):
        mark = shift(path(token[0]),cx-373,152,1.2,.83)
        mark = join(mark,box(cx-300,3,600,81))
    elif token == "--":
        mark = box(52,241,width-104,100)
    elif token == "++":
        mark = join(box(83,258,width-166,99),box(321,65,101,484),box(width-422,65,101,484))
    elif token == "::":
        mark = join(*(oval(x,y,67,67) for x in (185,405) for y in (190,420)))
    elif token == "||":
        mark = join(box(cx-154,-162,94,920),box(cx+60,-162,94,920))
    elif token == "//":
        mark = join(*(shift(path("/"),dx) for dx in (86,394)))
    else:
        first, second = token
        inset = 51 if token == "&&" else 83
        mark = join(shift(path(first),inset,34,.86,.89),
                    shift(path(second),width-inset-round(shape(second)[0]*.86),34,.86,.89))
    return width, mark
