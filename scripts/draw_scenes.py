#!/usr/bin/env python3
"""Draw the README's three illustrations, each in a light and a dark version.

  scenes/room-*.svg     a student, a pawn, and the shadow it casts
  scenes/pieces-*.svg   six projects as the six chess pieces, with live stars
  scenes/record-*.svg   a year of contributions as one black/white boundary

Standard library only; data comes through generate_stats.py. The only motion is
the shadow changing once, and it is skipped for prefers-reduced-motion.

Env: GITHUB_TOKEN (required), GH_LOGIN (default: yadavnikhil03)
"""
import base64
import json
import os
import sys
import urllib.request
from html import escape

import generate_stats as gs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scenes")
MAROON, MAROON_D = "#7a2136", "#4f1423"

THEMES = {
    "light": dict(wall="#d5d8dc", patch="#f3f4f5", shade="#a9afb6", low="#c3c7cc", desk="#33363c",
                  desk2="#1f2125", ink="#17181c", sub="#4d525a", hi="#4a4e56", lo="#1d1f24",
                  hair="#24262c", hair_l="#474b54", hair_d="#131418", skin="#e4ddd8", skin_d="#b5aca8",
                  shirt="#fafafa", accent=MAROON),
    "dark": dict(wall="#131418", patch="#363a42", shade="#15161a", low="#0d0e11", desk="#41454d",
                 desk2="#26282d", ink="#e8e9eb", sub="#a3a8b0", hi="#e8e9eb", lo="#9298a1",
                 hair="#2b2e35", hair_l="#535862", hair_d="#1a1c20", skin="#a59f9c", skin_d="#746e6d",
                 shirt="#c6cad0", accent="#c04a63"),
}

# Right half of each lathe-turned piece, origin at the centre of its foot.
FOOT = "M-.4 0H36V-9Q36-15 29-17Q27-26 18-36"
HALF = {
    "pawn": FOOT + "Q10-48 9-66H17Q18-71 12-73H8A17 17 0 0 0-.4-105Z",
    "rook": FOOT + "Q14-60 14-86H24V-118H14V-108H6V-118H-.4Z",
    "bishop": FOOT + "Q11-60 10-92H19Q20-98 13-100H9Q25-116 14-132Q8-140 4-144A5 5 0 0 0-.4-153Z",
    "queen": FOOT + "Q12-64 11-104H21Q22-110 14-112H11Q16-130 25-148L13-140L10-152L4-146A6.5 6.5 0 0 0-.4-160Z",
    "king": FOOT + "Q13-66 12-108H23Q24-114 15-116H12L21-146Q12-156 3-156V-166H10V-172H3V-181H-.4Z",
}
KNIGHT = ("M-36 0H36V-9Q36-15 29-17Q26-26 22-32C36-70 30-114-4-128L-8-141L-15-126C-25-118-31-104-43-89"
          "C-47-80-39-71-30-74C-22-80-14-82-6-84C-3-66-20-54-22-32Q-26-26-29-17Q-36-15-36-9Z")
KNIGHT_SIDE = "M0 0H36V-9Q36-15 29-17Q26-26 22-32C36-70 30-114-4-128C16-104 14-60 4-32Z"


def piece(name, left, right):
    """A piece lit from the left: one tone per side."""
    if name == "knight":
        return f'<path d="{KNIGHT}" fill="{left}"/><path d="{KNIGHT_SIDE}" fill="{right}"/>'
    return (f'<path d="{HALF[name]}" transform="scale(-1 1)" fill="{left}"/>'
            f'<path d="{HALF[name]}" fill="{right}"/>')


def font(name, family):
    with open(os.path.join(ROOT, "scripts", "fonts", name), "rb") as f:
        b = base64.b64encode(f.read()).decode("ascii")
    return f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{b}) format('woff2')}}"


def svg(h, title, body, css="", jp=False):
    fonts = font("mincho.woff2", "Mincho") + font("zen.woff2", "Zen")
    if jp:
        fonts += font("mincho-jp.woff2", "MinchoJP")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" '
            f'role="img" aria-label="{escape(title)}"><style>{fonts}text{{font-family:Zen,sans-serif}}'
            f'.m{{font-family:Mincho,serif}}.j{{font-family:MinchoJP,serif}}{css}'
            f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n')


def student(t):
    """The avatar's pose from behind. The blazer is the only colour in the room."""
    return f'''<path d="M716 262h50l4 48h-58z" fill="{t["skin_d"]}"/>
<path d="M704 304q36-20 74 0l6 18q-42-14-86 0z" fill="{t["shirt"]}"/>
<path d="M740 306C704 306 664 314 646 338C628 364 622 412 618 470H862C860 420 856 366 836 340C818 316 780 306 740 306Z" fill="{MAROON}"/>
<path d="M752 307C790 308 820 318 836 340C856 366 860 420 862 470H800C806 420 800 350 752 307Z" fill="{MAROON_D}"/>
<path d="M736 322v148" stroke="{MAROON_D}" stroke-width="3"/>
<path d="M812 324C850 326 884 360 908 394Q912 408 896 408H848C834 392 822 364 812 324Z" fill="{MAROON_D}"/>
<path d="M868 404L800 292L826 276L908 392Q908 408 890 408Z" fill="{MAROON}"/>
<path d="M793 290l32-21 6 10-32 21z" fill="{t["shirt"]}"/>
<path d="M794 288C780 270 778 250 784 238C794 228 808 238 814 250L823 268Z" fill="{t["skin"]}"/>
<path d="M784 246q14 0 22 12M783 256q12 2 18 12" fill="none" stroke="{t["skin_d"]}" stroke-width="2"/>
<g transform="rotate(7 745 235)"><path d="M690 232q-12-2-10 12t16 14z" fill="{t["skin"]}"/>
<path d="M742 160C722 160 700 170 690 190C678 194 672 206 668 216L684 212C680 230 680 246 684 258L674 272L692 268L690 288L706 276L710 296L724 280L736 302L746 282L760 300L768 280L782 290L782 270L798 272L792 254C798 236 798 214 790 196L804 200C798 184 784 172 770 166L784 150C768 148 758 154 750 160C748 146 738 138 722 138C732 144 738 152 742 160Z" fill="{t["hair"]}"/>
<path d="M684 258L674 272L692 268L690 288L706 276L710 296L724 280L736 302L746 282L760 300L768 280L782 290L782 270L798 272L792 254C776 268 756 256 742 264C722 270 702 264 684 258Z" fill="{t["hair_d"]}"/>
<path d="M688 218C692 194 712 178 740 176C720 186 706 200 702 222Z" fill="{t["hair_l"]}"/></g>'''


def room(t):
    b = (f'<rect width="1000" height="470" fill="{t["wall"]}"/><path d="M0 404h1000v66H0z" fill="{t["low"]}"/>'
         # light falling through a window that is never shown
         f'<path d="M322 404L388 44H640L574 404Z" fill="{t["patch"]}"/>'
         f'<g fill="{t["shade"]}" transform="translate(470 404) skewX(-10.4) scale(1.75)">'
         f'<g class="was" opacity="0"><path d="{HALF["pawn"]}"/><path d="{HALF["pawn"]}" transform="scale(-1 1)"/></g>'
         f'<g class="is"><path d="{HALF["king"]}"/><path d="{HALF["king"]}" transform="scale(-1 1)"/></g></g>'
         f'<text class="m" x="60" y="118" font-size="82" fill="{t["ink"]}">Nikhil</text>')
    for i, ch in enumerate("観察理解適応"):
        b += (f'<text class="j" x="78" y="{182 + i * 28 + i // 2 * 14}" font-size="25" text-anchor="middle" '
              f'fill="{t["sub"]}">{ch}</text>')
    b += (f'<path d="M0 404h1000v10H0z" fill="{t["desk"]}"/><path d="M0 414h1000v5H0z" fill="{t["desk2"]}"/>'
          f'<g transform="translate(470 404) scale(.62)">{piece("pawn", t["hi"], t["lo"])}</g>' + student(t))
    css = ('.was{animation:was 2.4s ease-in-out 1.6s backwards}.is{animation:is 2.4s ease-in-out 1.6s backwards}'
           '@keyframes was{from{opacity:1}to{opacity:0}}@keyframes is{from{opacity:0}to{opacity:1}}')
    return svg(470, "Nikhil. A student sits at a desk with one pawn. Its shadow on the wall is a king.", b, css, jp=True)


PROJECTS = [("Play-integrity-fix-guide", "king"), ("GameUnlocker", "queen"), ("SwapBoost-Pro", "rook"),
            ("CMF-Phone-2-Pro-Guide", "bishop"), ("CozyPixels", "knight"), ("Crunchyroll-Desktop-App", "pawn")]


def pieces(t, counts):
    b = f'<rect width="1000" height="350" fill="{t["wall"]}"/><path d="M0 262h1000v88H0z" fill="{t["low"]}"/>'
    for i, (repo, name) in enumerate(PROJECTS):
        x = 100 + i * 160
        # only the first piece carries the accent
        left, right = (MAROON, MAROON_D) if i == 0 else (t["hi"], t["lo"])
        b += (f'<path d="M{x - 40} 262h80l70 40h-80z" fill="{t["shade"]}" opacity=".55"/>'
              f'<g transform="translate({x} 270) scale(1.18)">{piece(name, left, right)}</g>'
              f'<text class="m" x="{x}" y="330" font-size="34" text-anchor="middle" fill="{t["ink"]}">{counts.get(repo, 0)}</text>')
    return svg(350, "Six chess pieces with star counts: "
               + ", ".join(f"{r} {counts.get(r, 0)}" for r, _ in PROJECTS), b)


def days(n):
    return f"{n} day" + ("" if n == 1 else "s")


def record(t, s):
    weekly, top, base = s["weekly"], 165, 372
    peak = max(weekly) or 1
    pts = [(i * 1000 / (len(weekly) - 1), base - 24 - (base - 24 - top) * v / peak) for i, v in enumerate(weekly)]
    line = f"M0 {pts[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):        # monotone: never overshoots the data
        mid = (x0 + x1) / 2
        line += f"C{mid:.1f} {y0:.1f} {mid:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
    b = (f'<rect width="1000" height="470" fill="{t["wall"]}"/><path d="{line}V470H0Z" fill="{t["ink"]}"/>'
         f'<text class="m" x="60" y="92" font-size="66" fill="{t["ink"]}">{s["total"]:,}</text>'
         f'<text x="62" y="126" font-size="24" fill="{t["sub"]}">contributions in a year</text>'
         f'<text x="940" y="92" font-size="24" text-anchor="end" fill="{t["sub"]}">Longest streak {days(s["longest"]["length"])}</text>'
         f'<text x="940" y="126" font-size="24" text-anchor="end" fill="{t["sub"]}">Current streak {days(s["current"]["length"])}</text>')
    k = weekly.index(max(weekly))
    px, py = pts[k]
    end = px > 760
    b += (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="{t["accent"]}"/>'
          f'<text x="{px + (-18 if end else 18):.1f}" y="{py + 8:.1f}" font-size="24"{" text-anchor=" + chr(34) + "end" + chr(34) if end else ""} '
          f'fill="{t["ink"]}">Best week, {weekly[k]}</text>')
    langs = s["by_size"]
    labels = [f'{name} {v / (s["code_bytes"] or 1):.0%}' for name, v in langs]
    gap = (880 - 13 * sum(map(len, labels))) / max(len(labels) - 1, 1)     # about 13px a letter
    x = 60
    for text in labels:
        b += f'<text x="{x:.0f}" y="434" font-size="24" fill="{t["wall"]}">{escape(text)}</text>'
        x += 13 * len(text) + gap
    return svg(470, f'{s["total"]} contributions in a year. Longest streak {days(s["longest"]["length"])}, current '
               f'{days(s["current"]["length"])}. Top languages: ' + ", ".join(n for n, _ in langs), b)


def star_counts(login, token):
    q = "query($l:String!){user(login:$l){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{name stargazerCount}}}}"
    req = urllib.request.Request(
        gs.API, data=json.dumps({"query": q, "variables": {"l": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        nodes = json.load(r)["data"]["user"]["repositories"]["nodes"]
    return {n["name"]: n["stargazerCount"] for n in nodes}


def main():
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is not set")
    login = os.environ.get("GH_LOGIN", "yadavnikhil03")
    user, counts = gs.fetch(login, token), star_counts(login, token)
    s = gs.summarise(user)
    s["code_bytes"] = sum(e["size"] for n in user["repositories"]["nodes"]
                          for e in (n.get("languages") or {}).get("edges") or [])
    os.makedirs(OUT, exist_ok=True)
    changed = []
    for mode, t in THEMES.items():
        for name, art in (("room", room(t)), ("pieces", pieces(t, counts)), ("record", record(t, s))):
            if gs.write(os.path.join(OUT, f"{name}-{mode}.svg"), art):
                changed.append(f"{name}-{mode}.svg")
    print("updated: " + (", ".join(changed) or "nothing"))


if __name__ == "__main__":
    main()
