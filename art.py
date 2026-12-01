"""Original pink landscapes drawn with SVG code."""
import base64


def tree(x, y, s=1.0):
    blobs = [(0, -62, 26), (-23, -48, 21), (23, -48, 21), (-9, -76, 18), (13, -72, 19)]
    out = f'<path d="M{x-6*s} {y} q{8*s} {-24*s} {1*s} {-48*s} h{10*s} q{-7*s} {26*s} {3*s} {48*s}z" fill="#9b6a6c"/>'
    for dx, dy, r in blobs:
        out += f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{r*s}" fill="#ff9fc4"/>'
    for dx, dy, r in blobs:
        out += f'<circle cx="{x+(dx-7)*s}" cy="{y+(dy-8)*s}" r="{r*s*.45}" fill="#ffc4db"/>'
    return out


def flower(x, y, colour):
    out = "".join(f'<circle cx="{x+a}" cy="{y+b}" r="5" fill="{colour}"/>'
                  for a, b in [(0, -6), (6, -1), (4, 5), (-4, 5), (-6, -1)])
    return out + f'<circle cx="{x}" cy="{y}" r="4" fill="#fff2a8"/>'


def face(x, y):
    return (f'<circle cx="{x-7}" cy="{y}" r="2.8" fill="#4a2f45"/><circle cx="{x+7}" cy="{y}" r="2.8" fill="#4a2f45"/>'
            f'<path d="M{x-4} {y+6} q4 5 8 0" stroke="#4a2f45" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{x-13}" cy="{y+6}" rx="4" ry="2.5" fill="#ff8fab"/><ellipse cx="{x+13}" cy="{y+6}" rx="4" ry="2.5" fill="#ff8fab"/>')


def girl(x, y):
    return (f'<circle cx="{x-23}" cy="{y-48}" r="11" fill="#7a4a55"/><circle cx="{x+23}" cy="{y-48}" r="11" fill="#7a4a55"/>'
            f'<circle cx="{x}" cy="{y-33}" r="25" fill="#7a4a55"/>'
            f'<path d="M{x-13} {y-12} L{x-24} {y+25} Q{x} {y+34} {x+24} {y+25} L{x+13} {y-12}z" fill="#ff6fa5"/>'
            f'<circle cx="{x}" cy="{y-29}" r="20" fill="#ffd9c0"/>'
            f'<path d="M{x-21} {y-34} Q{x-2} {y-66} {x+21} {y-34} Q{x+5} {y-47} {x-21} {y-34}z" fill="#7a4a55"/>'
            + face(x, y-28) +
            f'<path d="M{x-10} {y+28} v11 M{x+10} {y+28} v11" stroke="#a44870" stroke-width="7" stroke-linecap="round"/>')


def bunny(x, y, crown):
    out = (f'<ellipse cx="{x-10}" cy="{y-33}" rx="7" ry="20" fill="#fff"/><ellipse cx="{x+10}" cy="{y-33}" rx="7" ry="20" fill="#fff"/>'
           f'<ellipse cx="{x-10}" cy="{y-33}" rx="3" ry="13" fill="#ffc2d6"/><ellipse cx="{x+10}" cy="{y-33}" rx="3" ry="13" fill="#ffc2d6"/>'
           f'<ellipse cx="{x}" cy="{y+17}" rx="18" ry="15" fill="#fff"/><circle cx="{x}" cy="{y-5}" r="20" fill="#fff"/>' + face(x, y-6))
    if crown:
        out += f'<path d="M{x-10} {y-23} v-13 l5 6 l5 -10 l5 10 l5 -6 v13z" fill="#ffd166"/>'
    return out


def cottage(x, y):
    return (f'<rect x="{x}" y="{y}" width="82" height="52" rx="6" fill="#fff0dc"/>'
            f'<path d="M{x-12} {y+5} Q{x+41} {y-62} {x+94} {y+5} Q{x+41} {y-10} {x-12} {y+5}z" fill="#e8598f"/>'
            f'<rect x="{x+31}" y="{y+20}" width="22" height="32" rx="11" fill="#a86b78"/>'
            f'<circle cx="{x+15}" cy="{y+24}" r="9" fill="#bdeaf2" stroke="#fff" stroke-width="3"/>'
            f'<circle cx="{x+68}" cy="{y+24}" r="9" fill="#bdeaf2" stroke="#fff" stroke-width="3"/>')


# sky top, sky bottom, far hill, ground
THEMES = [("#ffc8e2", "#fff0e8", "#e7a9d6", "#bfe3a6"),   # blossom meadow
          ("#f7b6e6", "#d9f3ff", "#b6a5e8", "#a9dfc4"),   # lotus river
          ("#a98ad8", "#ffc1d9", "#7f6bb8", "#8cc7a4")]   # twilight castle


def scene(theme=0, progress=0.0):
    top, bottom, hill, ground = THEMES[theme % 3]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300">',
         f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>',
         '<rect width="800" height="300" rx="26" fill="url(#s)"/><circle cx="690" cy="60" r="30" fill="#fff4b8"/>']
    for x, y in [(120, 55), (430, 40), (560, 95)]:
        s.append(f'<g fill="#fff" opacity=".85"><ellipse cx="{x}" cy="{y}" rx="45" ry="14"/><circle cx="{x+8}" cy="{y-7}" r="19"/></g>')
    s.append(f'<path d="M0 185 L130 90 L240 175 L370 75 L520 180 L650 110 L800 185 V240 H0z" fill="{hill}"/>')
    if theme % 3 == 2:
        for x, h in [(330, 70), (362, 100), (398, 78)]:
            s.append(f'<rect x="{x}" y="{185-h}" width="26" height="{h}" fill="#f7d9ee"/><path d="M{x-4} {186-h} l17 -28 l17 28z" fill="#e8598f"/>')
    s.append(f'<path d="M0 180 Q200 140 410 187 T800 172 V274 Q800 300 774 300 H26 Q0 300 0 274z" fill="{ground}"/>')
    s.append('<path d="M455 176 C405 208 560 220 478 250 C420 272 440 290 405 300 H570 C545 275 640 252 565 225 C500 200 520 190 478 176z" fill="#8bdcec"/>')
    for x, y in [(505, 232), (475, 275), (530, 286), (497, 205)]:
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="6" fill="#74c99a"/><circle cx="{x+3}" cy="{y-4}" r="5" fill="#ff8fbd"/>')
    s.append('<path d="M0 270 Q170 218 300 248 T520 238 T700 205" fill="none" stroke="#ffe9c9" stroke-width="22" stroke-linecap="round" stroke-dasharray="28 8"/>')
    s += [tree(55, 222), tree(130, 195, .65), cottage(640, 150), tree(765, 245, 1.05), tree(350, 205, .6)]
    s += [girl(215, 232), bunny(275, 247, progress >= 1)]
    colours = ["#ff6fa5", "#b79cff", "#ffb26b", "#ffffff"]
    spots = [(35, 275), (95, 262), (160, 285), (330, 285), (375, 262), (610, 275), (655, 252),
             (705, 283), (755, 270), (585, 215), (310, 225), (120, 238)]
    for i, (x, y) in enumerate(spots[:round(min(progress, 1) * len(spots))]):
        s.append(flower(x, y, colours[i % 4]))
    return "".join(s) + "</svg>"


def as_img(svg):
    data = base64.b64encode(svg.encode()).decode()
    return f'<img alt="Pink garden landscape" style="width:100%" src="data:image/svg+xml;base64,{data}">'
