#!/usr/bin/env python3
"""Draw gaze.svg: the face from avatar.jpg, whose eyes open, drift, and settle on the visitor.

Below it is the number of profile visits. The light follows the time of day in
India and the glances change every hour. Standard library only.

  python scripts/draw_gaze.py [--visits 1234] [--hour 0-23] [--out gaze.svg]

Without --visits the number comes from the counter image in README.md, read in a
way that does not add a visit. With GITHUB_TOKEN set, star counts in README.md
are brought up to date as well.
"""
import argparse
import base64
import json
import os
import random
import re
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = timezone(timedelta(hours=5, minutes=30))
LOGIN = os.environ.get("GH_LOGIN", "yadavnikhil03")
COUNTER = "https://visitor-badge.laobi.icu/badge?query_only=true&page_id=" + os.environ.get("COUNTER_ID", f"{LOGIN}.{LOGIN}")
LAST = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/live/gaze.svg"
W, H = 1000, 600
FACE = (100, 128, 336, 180)         # the part of avatar.jpg that face.webp shows; the eyes below use avatar pixels
SKIN, INK = "#dac8d4", "#130c14"

#         light laid over the face, how strongly the edges fall away
LIGHT = {"dawn": ("#a9adcf", .72), "day": ("#e6dcdc", .66), "dusk": ("#e2a48e", .74), "night": ("#7f8fb6", .78)}

# Open and shut versions share the same commands, so one can become the other.
NEAR = dict(
    hole="M267.4 213C276 213 284 213.4 291 214.6C297 216 302 219.2 305.4 222.8C306.4 225 307.6 227 309 228.8C303 231 290 232 283 231C277 230.4 271 225 268.4 220Z",
    lash=("M265 210.2C274 210.4 284 211.2 292 213C300 215.2 308 218 313.6 221.4C310.5 222 308.3 220.6 306.5 220.3C307.8 223 309.4 226 310.6 229.6C308 228 305.5 225 304.6 222.8C300.5 219.3 296 216.8 291 215.8C284 214.8 276 214.7 268 214.9C268.6 217 269.4 219.3 269.8 221.6C266.5 219 265 214.6 265 210.2Z",
          "M264.5 216C270 225.5 277 229.3 284 230.2C294 231.2 304 228.8 313 224C311 226.5 309.5 227.5 308 228.3C308.8 229.6 309.8 230.8 310.6 232.4C308 232 306 231 304.6 229.9C300 232 293 233.2 287 232.8C280 232.2 272 228.5 268.6 224C268 226 267 227.6 265.6 229C266 225 265 220 264.5 216Z"),
    lid=("M264.6 210C274 210 284 210.8 292 212.6C300 214.8 308 217.6 313.6 221C308 217.6 300 214.8 292 212.6C284 210.8 274 210 264.6 210Z",
         "M264.6 210C274 210 284 210.8 292 212.6C300 214.8 308 217.6 313.6 221C311 229 302 232.4 290 232.4C278 232 268 226 264.6 210Z"),
    white='''<path d="M262 208H314V236H262Z" fill="#dfdff5"/><path d="M262 208H277V221H262Z" fill="#b7c0cc"/><path d="M288 212L306 219V228C301 222.4 296 220 288 219Z" fill="#a9afcc"/>''',
    iris='''<path d="M274.6 211V221.6C275 227 279 230.4 282.6 230.3C287.6 230 291.4 225 291.4 219V211Z" fill="#2c1a33"/>
<path d="M277.4 211V219C278 223 281 224.6 283.4 224.4C286.6 224 288.4 221 288.4 217V211Z" fill="#170d1b"/>
<ellipse cx="282.4" cy="227.2" rx="3.3" ry="2.3" fill="#9a929c"/>
<path d="M274 221.8C276 221.2 278.2 221.7 279.4 222.8C279 224.4 277 225.2 275.2 224.8Z" fill="#f2e9f0"/>''',
    line="M273.2 226.2C274.8 228.2 277 229.8 280 230.2M284 231.4C288 231.8 292 231.7 295 231.4", travel=1)
FAR = dict(
    hole="M338.2 238C342 235 349 235.8 351.4 240C351.5 245 351 249 350 251.5C346 252.5 342 252 340.5 250.8C338.5 247.5 337.8 243 338.2 238Z",
    lash=("M336.9 239.6C339 234 346 232.8 351 236C354 238 356.5 240.5 357 243C354 243 352 241.8 350.5 239.8C347 236.4 341 236 336.9 239.6Z",
          "M337.8 246.5C341 250.5 347 251 351 248.5C354 246.5 356 244.5 357 242.5C356.5 246 354 249 351.5 250.6C347 253.4 341 253 337.8 246.5Z"),
    lid=("M337 239C339 233.6 346 232.6 351 235.6C354 237.6 356.4 240 357 242.5C356.4 240 354 237.6 351 235.6C346 232.6 339 233.6 337 239Z",
         "M337 239C339 233.6 346 232.6 351 235.6C354 237.6 356.4 240 357 242.5C356 247 353.6 250 351 251.6C346 253.6 339.6 252 337 239Z"),
    white='''<path d="M336 233H354V254H336Z" fill="#d9d5e8"/><path d="M336 233H354V243H336Z" fill="#a9afcc"/>''',
    iris='''<path d="M337 233H348.6V239C348.6 245 346 250 342.4 250C339 249.8 337 244.6 337 239Z" fill="#1f1226"/>
<ellipse cx="343.4" cy="240" rx="3" ry="4.2" fill="#170d1b"/><ellipse cx="340.2" cy="245.6" rx="1.3" ry="2" transform="rotate(-24 340 245)" fill="#a99daa"/>''',
    line="M341.2 250.9C343 251.9 345 252.3 346.6 252.3", travel=.6)


def light_at(hour):
    return "dawn" if 5 <= hour < 9 else "day" if 9 <= hour < 17 else "dusk" if 17 <= hour < 20 else "night"


def font(name, family):
    with open(os.path.join(ROOT, "scripts", "fonts", name), "rb") as f:
        return f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{base64.b64encode(f.read()).decode()}) format('woff2')}}"


def performance(rng, length=24.0):
    """One loop of glances and blinks: (glances, blink times, length). It starts and ends on the visitor."""
    gaze, blinks, t = [(0, 0, 0)], [], rng.uniform(3, 4.5)
    while t < length - 5:
        # his face is turned to our right, so that is where he looks away to
        x, y = rng.choice([5, 6.5, 7.5, 7.5, -3]), rng.choice([-.6, 0, 1])
        hold = rng.uniform(1, 2.2)
        gaze += [(t, 0, 0), (t + .14, x, y), (t + .14 + hold, x, y), (t + .32 + hold, 0, 0)]
        blinks.append(t + hold + rng.uniform(1.4, 2.4))
        t += hold + rng.uniform(4.5, 6.5)
    gaze.append((length, 0, 0))
    return gaze, [b for b in blinks if b < length - 1], length


def blinking(shapes, blinks, length):
    """SMIL for a lid or its lashes: open once, slowly, then blink on schedule."""
    o, s = shapes
    keys, vals = [0], [o]
    for b in blinks:
        keys += [b, b + .09, b + .15, b + .34]
        vals += [o, s, s, o]
    times = ";".join(f"{k / length:.4f}" for k in keys + [length])
    return (f'<animate attributeName="d" begin="0s" dur="3.2s" values="{s};{s};{o}" keyTimes="0;.42;1" calcMode="spline" '
            f'keySplines="0 0 1 1;.6 0 .15 1"/>'
            f'<animate attributeName="d" begin="4.4s" dur="{length:g}s" repeatCount="indefinite" values="{";".join(vals + [o])}" keyTimes="{times}"/>')


def eye(e, act, name):
    look = lid = lash = ""
    if act:
        gaze, blinks, length = act
        k, lid, lash = e["travel"], blinking(e["lid"], blinks, length), blinking(e["lash"], blinks, length)
        look = (f'<animateTransform attributeName="transform" type="translate" begin="0s" dur="4.4s" values="{7 * k:g} 0;{7 * k:g} 0;0 0;0 0" keyTimes="0;.84;.88;1"/>'
                f'<animateTransform attributeName="transform" type="translate" begin="4.4s" dur="{length:g}s" repeatCount="indefinite" '
                f'values="{";".join(f"{x * k:g} {y * k:g}" for _, x, y in gaze)}" keyTimes="{";".join(f"{t / length:.4f}" for t, _, _ in gaze)}"/>')
    return (f'<clipPath id="{name}"><path d="{e["hole"]}"/></clipPath><path d="{e["hole"]}" fill="{SKIN}" stroke="{SKIN}" stroke-width="1.6"/>'
            f'<g clip-path="url(#{name})">{e["white"]}<g>{look}{e["iris"]}</g></g>'
            f'<path d="{e["line"]}" fill="none" stroke="#4c3a4e" stroke-width=".8" stroke-linecap="round"/>'
            f'<path d="{e["lid"][0]}" fill="{SKIN}">{lid}</path><path d="{e["lash"][0]}" fill="{INK}">{lash}</path>')


def draw(visits, now):
    tint, edge = LIGHT[light_at(now.hour)]
    act = performance(random.Random(now.strftime("%Y-%m-%d %H")))
    label = f"{visits:,}"
    title = f"{label} profile visits. A boy rests his chin on his hand. His eyes open, drift away, then settle on you."
    with open(os.path.join(ROOT, "scripts", "face.webp"), "rb") as f:
        face = base64.b64encode(f.read()).decode()
    x, y, w, h = FACE
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<style>{font("mincho.woff2", "Mincho")}{font("zen.woff2", "Zen")}
.still{{display:none}}.lit{{animation:lit 3.6s ease-out both}}@keyframes lit{{0%,25%{{opacity:.1}}to{{opacity:1}}}}
@media(prefers-reduced-motion:reduce){{.live{{display:none}}.still{{display:inline}}.lit{{animation:none}}}}</style>
<defs><radialGradient id="edge" gradientUnits="userSpaceOnUse" cx="600" cy="280" r="560" gradientTransform="translate(0 70) scale(1 .75)"><stop offset=".3" stop-color="#07070a" stop-opacity="0"/><stop offset="1" stop-color="#07070a" stop-opacity="{edge + .2:.2f}"/></radialGradient>
<linearGradient id="fall" x2="0" y2="1"><stop offset=".5" stop-color="#07070a" stop-opacity="0"/><stop offset=".75" stop-color="#07070a"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="#07070a"/>
<g class="lit"><g transform="scale({W / w:.4f}) translate({-x} {-y})"><image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/webp;base64,{face}"/>
<g class="live">{eye(NEAR, act, "a")}{eye(FAR, act, "b")}</g><g class="still">{eye(NEAR, None, "c")}{eye(FAR, None, "d")}</g></g>
<rect width="{W}" height="{H}" fill="{tint}" style="mix-blend-mode:multiply"/><rect width="{W}" height="{H}" fill="url(#edge)"/></g>
<rect width="{W}" height="{H}" fill="url(#fall)"/>
<text x="500" y="520" font-family="Mincho,serif" font-size="96" text-anchor="middle" fill="#f1f1f3">{label}</text>
<text x="500" y="566" font-family="Zen,sans-serif" font-size="26" text-anchor="middle" fill="#a4a6ae">profile visits</text>
</svg>
'''


def get(url, headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-readme", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def count_visits():
    """The counter errors until a page has its first visit, and now and then after. Fall back to the last number shown."""
    try:
        numbers = re.findall(r">([\d,]+)</text>", get(COUNTER))
    except OSError:
        numbers = []
    if not numbers:
        try:
            numbers = re.findall(r'aria-label="([\d,]+) profile visits', get(LAST))
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            numbers = ["0"]         # nothing published yet
    return int(numbers[-1].replace(",", ""))


def update_stars(token):
    query = "query($l:String!){user(login:$l){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{name stargazerCount}}}}"
    answer = json.loads(get("https://api.github.com/graphql", {"Authorization": f"bearer {token}", "Content-Type": "application/json"},
                            json.dumps({"query": query, "variables": {"l": LOGIN}}).encode()))
    stars = {n["name"]: n["stargazerCount"] for n in answer["data"]["user"]["repositories"]["nodes"]}
    readme = os.path.join(ROOT, "README.md")
    with open(readme, encoding="utf-8") as f:
        text = f.read()
    new = re.sub(r"(<!-- stars:([\w.-]+) -->)\d*", lambda m: m[1] + str(stars.get(m[2], 0)), text)
    if new != text:
        with open(readme, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--visits", type=int)
    a.add_argument("--hour", type=int)
    a.add_argument("--out", default=os.path.join(ROOT, "gaze.svg"))
    a = a.parse_args()
    now = datetime.now(IST)
    if a.hour is not None:
        now = now.replace(hour=a.hour)
    art = draw(count_visits() if a.visits is None else a.visits, now)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(art)
    if os.environ.get("GITHUB_TOKEN"):
        update_stars(os.environ["GITHUB_TOKEN"])


if __name__ == "__main__":
    main()
