"""Gera todos os SVGs de assets/. Edite os textos em CARDS/BUTTONS e rode:
    pip install fonttools
    python tools/build_assets.py
"""
import random
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
OUT.mkdir(exist_ok=True)

NIGHT, DEEP, PANEL, EDGE = "#0a0f24", "#111936", "#0f1630", "#2c3f73"
ICE, FOAM, CREAM, GOLD, CORAL, MUTED = "#7fe3ff", "#d8f6ff", "#f7ecd0", "#ffc857", "#ff7a59", "#a9b8dc"


class Font:
    def __init__(self, name):
        self.f = TTFont(ROOT / "fonts" / name)
        self.gs, self.cmap = self.f.getGlyphSet(), self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.gs[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def text(self, s, x, y, size, fill, extra=""):
        """Texto como path: SVG dentro de <img> nao carrega fonte externa."""
        k, pen = size / self.upm, SVGPathPen(self.gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.gs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k
        return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


PRESS = Font("press-start-2p-latin-400-normal.woff")
VT = Font("vt323-latin-400-normal.woff")


class Px:
    """Tela de pixels: junta pixels iguais em faixas para o arquivo ficar leve."""
    def __init__(self):
        self.p = {}

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.p[i, j] = c

    def art(self, x, y, rows, pal):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in pal:
                    self.p[x + i, y + j] = pal[ch]

    def svg(self):
        by = {}
        for (x, y), c in sorted(self.p.items(), key=lambda t: (t[0][1], t[0][0])):
            runs = by.setdefault(c, [])
            if runs and runs[-1][1] == y and runs[-1][0] + runs[-1][2] == x:
                runs[-1][2] += 1
            else:
                runs.append([x, y, 1])
        return "".join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{w}v1h-{w}z" for x, y, w in r)}"/>' for c, r in by.items())


def save(name, w, h, vb, title, css, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}" role="img" '
        f'shape-rendering="crispEdges"><title>{title}</title><style>{css}'
        f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>', "utf-8")


# ---------------------------------------------------------------- HERO
def hero():
    W, H, SEA = 282, 126, 92
    rnd = random.Random(11)
    sky = Px()
    bands = [(0, "#0a0f24"), (26, "#0f1737"), (50, "#16234f"), (70, "#20356b"), (83, "#2d4d87")]
    for (y0, c), (y1, _) in zip(bands, bands[1:] + [(SEA + 3, "")]):
        sky.rect(0, y0, W, y1 - y0, c)
    for y0, c in bands[1:]:                      # dithering entre as faixas
        for x in range(0, W):
            if x % 2 == 0: sky.p[x, y0 - 1] = c
            if x % 4 == 1: sky.p[x, y0 - 2] = c
    MX, MY, R = 226, 38, 25                      # lua
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            d = x * x + y * y
            if d <= R * R + 8:
                sky.p[MX + x, MY + y] = "#fff6d8" if (x + 4) ** 2 + (y + 4) ** 2 < (R - 3) ** 2 else "#ecdcae"
    for cx, cy, r in [(-10, -8, 4), (6, -15, 2), (-15, 5, 2), (12, 10, 3)]:
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y <= r * r: sky.p[MX + cx + x, MY + cy + y] = "#dccb98"
    groups = [Px(), Px(), Px()]
    for i in range(75):
        x, y = rnd.randrange(3, W - 3), rnd.randrange(3, 78)
        if (x - MX) ** 2 + (y - MY) ** 2 > 900 and not (x < 194 and (4 < y < 16 or 24 < y < 80)):
            g = groups[i % 3]
            g.p[x, y] = FOAM if i % 4 else ICE
            if i % 13 == 0:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): g.p[x + a, y + b] = "#5c86b8"
    stars = "".join(f'<g class="tw" style="animation-delay:-{i * 1.3}s">{g.svg()}</g>' for i, g in enumerate(groups))

    # barco (origem local)
    b = Px()
    wood, dark, lite = "#8a4b32", "#54291f", "#bd7146"
    for i in range(13):                          # casco
        b.rect(4 + i // 2 + (i > 9) * 2, 44 + i, 62 - i - (i > 9) * 3, 1, dark if i in (4, 8) or i > 10 else wood)
    b.rect(0, 40, 17, 4, wood); b.rect(0, 39, 17, 1, lite); b.rect(2, 44, 6, 3, dark)      # popa
    b.rect(3, 43, 64, 1, lite)
    for k in range(9): b.p[67 + k, 42 - k // 2] = lite; b.p[67 + k, 43 - k // 2] = dark  # gurupes
    for x in (20, 30, 40, 50): b.rect(x, 49, 3, 3, "#ffb84d")
    b.rect(34, 2, 2, 41, dark); b.rect(16, 14, 2, 26, dark); b.rect(55, 14, 2, 29, dark)
    def sail(x, y, w, h):
        for j in range(h):
            bulge = [0, 1, 2, 2, 3, 3][min(j, h - 1 - j, 5)]
            b.rect(x, y + j, w + bulge, 1, CREAM)
            b.rect(x, y + j, 3, 1, "#cdb995")
        b.rect(x - 1, y - 1, w + 2, 1, dark)
    sail(25, 10, 21, 25); sail(9, 18, 14, 17); sail(50, 18, 12, 18)
    b.art(31, 17, ["...a...a...", ".a..aaa..a.", "..a..a..a..", "...a.a.a...", ".a..aaa..a.", "aaaaaaaaaaa",
                   ".a..aaa..a.", "...a.a.a...", "..a..a..a..", ".a..aaa..a.", "...a...a..."], {"a": "#3f8fc4"})  # floco = frost
    boat = b.svg()
    flag = []
    for k in range(2):
        f = Px()
        for x in range(15):
            f.rect(20 + x, -7 + ((x // 4 + k) % 2), 1, 9, "#1a1626")
        f.art(24, -5, ["wwwww", "w.w.w", "wwwww", ".w.w."], {"w": "#ffffff"})
        flag.append(f'<g class="f{k}">{f.svg()}</g>')
    b2 = Px(); b2.rect(34, -8, 2, 10, dark); flagpole = b2.svg()
    cat = Px()                                   # gato na popa: The Wandering Tail
    cat.art(3, 28, ["k...k..", "kkkkk..", "kykyk..", "kkkkk..", ".kkkk..", ".kkkkk.", ".kkkkkk", ".kkkkkk", ".kkkkkk", ".kk.kk.", ".kk.kk."],
            {"k": "#17131f", "y": GOLD})
    tails = []
    for k, rows in enumerate((["..kk", "...k", "...k", "..kk", "kkk."], ["....", ".kk.", "..kk", "...k", "kkkk"])):
        t = Px(); t.art(9, 31, rows, {"k": "#17131f"}); tails.append(f'<g class="f{k}">{t.svg()}</g>')

    # mar: cada camada se repete a cada P pixels e desliza em passos
    P = 24
    def wave(y, c, crest, cls, off):
        w = Px()
        for x in range(-P, W + P):
            t = (x + off) % P
            up = 2 if 7 <= t < 13 else 1 if 4 <= t < 16 else 0
            w.rect(x, y - up, 1, H - y + up, c)
            if up == 2 or t in (5, 14): w.p[x, y - up] = crest
        return f'<g class="{cls}">{w.svg()}</g>'
    back = wave(SEA + 1, "#1d4c80", "#5aa9d6", "w1", 0)
    mid = wave(SEA + 9, "#163a6b", "#3f86bd", "w2", 9)
    front = wave(SEA + 19, "#0f2850", "#2c64a0", "w3", 4)
    glint = Px()
    for i in range(12):
        glint.rect(MX - 16 + rnd.randrange(24), SEA + 2 + i // 2, rnd.randrange(3, 8), 1, "#cfe3d6")
    fish = Px(); fish.art(0, 0, ["..ooo..o", ".oowooo.", "oooooooo", ".ooooo.o", "..oo...."], {"o": CORAL, "w": "#fff"})
    shoot = "".join(f'<rect x="{i * 2}" y="{-i}" width="2" height="1" fill="{c}"/>' for i, c in enumerate(["#fff", "#fff", FOAM, ICE, "#5c86b8", "#34558f"]))

    text = (PRESS.text("KELVIN ROSA", 15, 45, 16, "#050816") + PRESS.text("KELVIN ROSA", 13, 43, 16, FOAM)
            + PRESS.text("SENIOR GAME DEVELOPER", 13, 58, 8, ICE)
            + f'<g class="blink">{PRESS.text("PRESS START", 25, 78, 8, GOLD)}'
              '<path fill="#ffc857" d="M13 71h2v7h-2zM15 72h2v5h-2zM17 73h2v3h-2zM19 74h1v1h-1z"/></g>')
    hud = PRESS.text("1P", 13, 14, 8, CORAL) + PRESS.text("FROST", 33, 14, 8, "#ffffff")
    css = ("@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}.tw{animation:tw 3.9s steps(4) infinite}"
           "@keyframes bk{0%,60%{opacity:1}61%,100%{opacity:0}}.blink{animation:bk 1.3s infinite}"
           "@keyframes bob{0%,100%{transform:translate(0,0)}25%{transform:translate(0,1px)}50%{transform:translate(0,2px)}75%{transform:translate(0,1px)}}.boat{animation:bob 3.2s steps(1) infinite}"
           f"@keyframes s{{to{{transform:translate(-{P}px,0)}}}}.w1{{animation:s 7.2s steps({P}) infinite}}.w2{{animation:s 4.8s steps({P}) infinite}}.w3{{animation:s 3.6s steps({P}) infinite}}"
           "@keyframes a{0%,49%{opacity:1}50%,100%{opacity:0}}@keyframes b{0%,49%{opacity:0}50%,100%{opacity:1}}.f0{animation:a .9s infinite}.f1{opacity:0;animation:b .9s infinite}"
           "@keyframes jump{0%,70%{transform:translate(150px,118px)}78%{transform:translate(143px,92px)}82%{transform:translate(136px,86px)}86%{transform:translate(129px,90px)}94%,100%{transform:translate(120px,118px)}}.fish{transform:translate(150px,130px);animation:jump 9s infinite}"
           "@keyframes sh{0%,86%{transform:translate(170px,6px);opacity:0}87%{opacity:1}94%{opacity:1}96%,100%{transform:translate(90px,46px);opacity:0}}.sh{opacity:0;animation:sh 11s linear infinite}")
    body = (f'<clipPath id="c"><path d="M2 0H{W-2}V1H{W-1}V2H{W}V{H-2}H{W-1}V{H-1}H{W-2}V{H}H2V{H-1}H1V{H-2}H0V2H1V1H2z"/></clipPath><g clip-path="url(#c)">'
            f'{sky.svg()}{stars}<g class="sh">{shoot}</g>{back}{glint.svg()}'
            f'<g transform="translate(192 47)"><g class="boat">{flagpole}{"".join(flag)}{boat}{cat.svg()}{"".join(tails)}</g></g>'
            f'{mid}<g class="fish">{fish.svg()}</g>{front}{hud}{text}</g>')
    save("hero.svg", W * 3, H * 3, f"0 0 {W} {H}", "Kelvin Rosa, Senior Game Developer. Press start.", css, body)


# ---------------------------------------------------------------- ICONES 16x16
ICONS = {
    "board": (["................", ".eeeeeeeeeeeeee.", ".edddddddddddde.", ".ediiidgggdccde.", ".ediiidgggdccde.", ".edddddddddddde.", ".ediiidgggdddde.",
               ".ediiidgggdddde.", ".edddddddddddde.", ".ediiidddddddde.", ".ediiidddddddde.", ".edddddddddddde.", ".eeeeeeeeeeeeee.", "................"], {}),
    "tv": (["....w......w....", ".....w....w.....", ".eeeeeeeeeeeeee.", ".eddddddddddeee.", ".edcddddddddege.", ".edcccddddddeee.", ".edcccccddddege.", ".edcccccccddeee.", ".edcccccddddeie.", ".edcccddddddeie.", ".edcddddddddeee.", ".eddddddddddeee.", ".eeeeeeeeeeeeee.", "...ee......ee..."], {}),
    "ghost": (["................", ".....wwwwww.....", "....wwwwwwww....", "...wwwwwwwwww...", "...wwkkwwkkww...", "...wwkkwwkkww...", "...wwwwwwwwww...", "...wwwwkkwwww...",
               "...wwwwkkwwww...", "..wwwwwwwwwwww..", "..wwwwwwwwwwww..", "..wwwwwwwwwwww..", "..ww.wwww.wwww..", "..w...ww...ww..."], {}),
    "eye": (["................", "................", ".....wwwwww.....", "...wwwwwwwwww...", "..wwwwccccwwww..", ".wwwwcckkccwwww.", "wwwwwckkkkcwwwww", ".wwwwckkkkcwwww.",
             ".wwwwcckkccwwww.", "..wwwwccccwwww..", "...wwwwwwwwww...", ".....wwcwww.....", ".......c........", ".......c........"], {}),
    "sword": (["............www.", "...........wwiw.", "..........wwiww.", ".........wwiww..", "........wwiww...", ".......wwiww....", "..g...wwiww.....", "..gg.wwiww......",
               "...ggwiww.......", "....ggww........", "...bbggg........", "..bbb..gg.......", ".bbb............", ".bb............."], {}),
    "cal": (["...w......w.....", "...w......w.....", ".cccccccccccccc.", ".cccccccccccccc.", ".wwwwwwwwwwwwww.", ".wiiwiiwiiwiiww.", ".wiiwiiwiiwiiww.", ".wwwwwwwwwwwwww.",
             ".wiiwiiwggwddww.", ".wiiwiiwggwddww.", ".wwwwwwwwwwwwww.", ".wddwddwddwddww.", ".wddwddwddwddww.", ".wwwwwwwwwwwwww."], {}),
}
PAL = dict(e="#5674ad", d="#22315f", i=ICE, g=GOLD, c=CORAL, w="#f2f7ff", k="#15112a", b="#a05a3a")


def frame(w, h, c=EDGE):
    return (f'<path fill="{c}" d="M4 0H{w-4}V4H{w}V{h-4}H{w-4}V{h}H4V{h-4}H0V4H4z"/>'
            f'<path fill="{PANEL}" d="M4 4H{w-4}V{h-4}H4z"/>')


CARDS = [  # arquivo, icone, titulo, 2 linhas, tag, cor da tag
    ("quest-utrello", "board", "UTRELLO", ["Trello boards inside the Unity", "Editor: cards, lists, checklists."], "UNITY TOOL", ICE),
    ("quest-utube", "tv", "UTUBE", ["YouTube playback for Unity, with", "360 and 3D video support."], "UNITY PLUGIN", ICE),
    ("quest-beyond-the-veil", "ghost", "BEYOND THE VEIL", ["Horror visual novel made for", "Spooktober 2024 in 30 days."], "GAME JAM", CORAL),
    ("quest-disbelief", "eye", "DISBELIEF", ["3D horror by a team of two for", "Scream Jam 2024, in one week."], "GAME JAM", CORAL),
    ("quest-3d-roguelike", "sword", "3D ROGUELIKE", ["3D shooter inspired by Vampire", "Survivors, built in Unreal C++."], "UNREAL C++", GOLD),
    ("quest-sprint-tracker", "cal", "SPRINT TRACKER", ["Turns an Outlook calendar into", "a sprint log. Desktop app."], "PYTHON", GOLD),
]


def card(name, icon, title, lines, tag, col):
    W, H = 416, 140
    p = Px(); p.art(0, 0, ICONS[icon][0], PAL)
    tw = PRESS.width(tag, 8)
    body = (frame(W, H) + f'<path fill="{DEEP}" d="M16 22H100V118H16z"/><g transform="translate(26 42) scale(4)" class="ic">{p.svg()}</g>'
            + PRESS.text(title, 114, 42, 16, "#ffffff") + "".join(VT.text(l, 114, 66 + 20 * i, 21, MUTED) for i, l in enumerate(lines))
            + f'<path fill="{col}" d="M114 102h{tw+14:.0f}v18h-{tw+14:.0f}z"/>' + PRESS.text(tag, 121, 115, 8, NIGHT))
    save(name + ".svg", W, H, f"0 0 {W} {H}", f"{title.title()}: {' '.join(lines)}",
         "@keyframes h{0%,100%{transform:translate(26px,42px) scale(4)}50%{transform:translate(26px,38px) scale(4)}}.ic{animation:h 1.8s steps(1) infinite}", body)


def main_quest():
    W, H = 846, 160
    fr = [["................", "................", "................", "................", ".......l........", ".......l........", ".......l........"],
          ["................", "................", "....ll..........", "....lll.........", "......ll.ll.....", ".......lll......", ".......l........"],
          ["....rr.rr.......", "....rrgrr.......", ".....rrr........", ".ll....l..ll....", ".llll..l.lll....", "...lll.lll......", ".......l........"]]
    pal = dict(l="#7ddb7a", r=CORAL, g=GOLD, b="#8a4b32", d="#54291f")
    g = ""
    for i, rows in enumerate(fr):
        p = Px(); p.art(0, 2, rows, pal); g += f'<g class="g{i}">{p.svg()}</g>'
    pot = Px(); pot.art(0, 9, ["..bbbbbbbbbbb...", "...bbbbbbbbb....", "...dbbbbbbbd....", "....bbbbbbb....."], pal)
    body = (frame(W, H, GOLD) + f'<path fill="{DEEP}" d="M20 20H132V140H20z"/><g transform="translate(36 44) scale(5)">{g}{pot.svg()}</g>'
            + PRESS.text("MAIN QUEST", 154, 42, 12, GOLD) + PRESS.text("SEEDS OF NATURE", 154, 78, 28, "#ffffff")
            + VT.text("Survival, simulation and farming in Unreal Engine: the game", 154, 108, 28, MUTED)
            + VT.text("I keep prototyping, rethinking and starting over.", 154, 134, 28, MUTED))
    css = "".join(f"@keyframes g{i}{{{k}}}.g{i}{{animation:g{i} 6s steps(1) infinite}}" for i, k in enumerate(
        ["0%{opacity:1}20%,100%{opacity:0}", "0%{opacity:0}20%{opacity:1}40%,100%{opacity:0}", "0%{opacity:0}40%,100%{opacity:1}"]))
    css += "@media (prefers-reduced-motion:reduce){.g0,.g1{opacity:0}}"
    save("main-quest.svg", W, H, f"0 0 {W} {H}", "Main quest: Seeds of Nature", css, body)


BUTTONS = [("btn-devlog", "DEVLOG", GOLD), ("btn-linkedin", "LINKEDIN", ICE), ("btn-twitch", "TWITCH", "#b79bff"), ("btn-instagram", "INSTAGRAM", "#ff9ab0")]


def button(name, label, col):
    W, H = round(PRESS.width(label, 12)) + 36, 40
    save(name + ".svg", W, H, f"0 0 {W} {H}", label.title(), "",
         f'<path fill="#070b1b" d="M4 4H{W-4}V8H{W}V{H-4}H{W-4}V{H}H4V{H-4}H0V8H4z"/><path fill="{col}" d="M4 0H{W-4}V4H{W}V{H-8}H{W-4}V{H-4}H4V{H-8}H0V4H4z"/>'
         f'<path fill="#fff" opacity=".45" d="M4 4H{W-4}V8H4z"/>' + PRESS.text(label, 18, 25, 12, NIGHT))


hero(); main_quest()
for c in CARDS: card(*c)
for b in BUTTONS: button(*b)
