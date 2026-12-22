"""Builds the animated SVGs in assets/. Usage: python tools/build_art.py <folder with the two @fontsource packages>

GitHub shows README images in a sandbox: no scripts or web fonts, so motion is
plain CSS and each SVG carries its own small font subset.
"""
import base64
import io
import math
import random
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

FONTS = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

NIGHT, NAVY, TEAL, CORAL, AMBER, CREAM = "#0b1a33", "#14305a", "#0d5560", "#ff6b4f", "#ffb347", "#fff0d8"
FACES = {
    "D": FONTS / "sofia-sans-extra-condensed/files/sofia-sans-extra-condensed-latin-800-normal.woff2",
    "T": FONTS / "instrument-sans/files/instrument-sans-latin-600-normal.woff2",
}


def face(name: str, text: str) -> str:
    font = TTFont(FACES[name])
    sub = subset.Subsetter()
    sub.populate(text=text + " ")
    sub.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{data})}}"


def save(name: str, w: int, h: int, label: str, css: str, body: str, display: str, text: str, radius: int = 28) -> None:
    style = (
        face("D", display) + face("T", text)
        + ".d{font-family:D,Impact,sans-serif}.t{font-family:T,'Segoe UI',Helvetica,sans-serif}"
        + css + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
        f"<style>{style}</style><defs><clipPath id=\"frame\"><rect width=\"{w}\" height=\"{h}\" rx=\"{radius}\"/></clipPath></defs>"
        f'<g clip-path="url(#frame)">{body}</g></svg>'
    )
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print(name, len(svg) // 1024, "KB")


def arc(cx: float, cy: float, r: float, a0: float, a1: float) -> str:
    p = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (a0, a1)]
    return f"M{p[0][0]:.1f} {p[0][1]:.1f}A{r} {r} 0 {int(a1 - a0 > 180)} 1 {p[1][0]:.1f} {p[1][1]:.1f}"


# ---------------------------------------------------------------- hero
def menubar(w: int, s: float) -> str:
    """The author's own three apps, running in the menu bar."""
    out = [f'<rect width="{w}" height="{44 * s}" fill="{NIGHT}" opacity=".72"/>']
    x = w - 30 * s
    y = 22 * s
    for r, c, k in ((11, "#ff9a62", 1), (11, "#5cb3ff", 2), (11, "#d48cf0", 3)):
        x -= 14 * s
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r * s}" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="{4 * s}"/>'
            f'<circle class="ring r{k}" cx="{x}" cy="{y}" r="{r * s}" pathLength="100" fill="none" stroke="{c}" stroke-width="{4 * s}" stroke-linecap="round" transform="rotate(-90 {x} {y})"/>'
        )
        x -= 20 * s
    x -= 8 * s
    for name, c, k in (("SSD", "#9be36b", 3), ("RAM", "#ffd24a", 2), ("CPU", "#3ddcf0", 1)):
        out.append(f'<text class="t" x="{x}" y="{y + 5 * s}" font-size="{14 * s}" fill="#fff" text-anchor="end">{name}</text>')
        x -= 53 * s
        d = arc(x, y + 2 * s, 11 * s, 135, 405)
        out.append(
            f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="{4 * s}" stroke-linecap="round"/>'
            f'<path class="g g{k}" d="{d}" pathLength="100" fill="none" stroke="{c}" stroke-width="{4 * s}" stroke-linecap="round"/>'
        )
        x -= 26 * s
    out.append(f'<path d="M{x + 4 * s} {y - 7 * s}l{-7 * s} {7 * s}l{7 * s} {7 * s}" fill="none" stroke="#fff" stroke-width="{3 * s}" stroke-linecap="round" stroke-linejoin="round"/>')
    x -= 28 * s
    for i in range(5):
        cx = x - i * 28 * s
        shape = [
            f'<circle cx="{cx}" cy="{y}" r="{8 * s}"/>', f'<rect x="{cx - 8 * s}" y="{y - 7 * s}" width="{16 * s}" height="{14 * s}" rx="{4 * s}"/>',
            f'<path d="M{cx - 8 * s} {y + 7 * s}L{cx} {y - 8 * s}L{cx + 8 * s} {y + 7 * s}z"/>',
        ][i % 3]
        out.append(f'<g class="tuck" style="animation-delay:{i * .09:.2f}s" fill="#fff">{shape}</g>')
    return "".join(out)


def skyline(w: int, base: float, s: float, rnd: random.Random) -> str:
    far, near, lit = [], [], []
    x = -10.0
    while x < w:
        bw, bh = rnd.randint(34, 70) * s, rnd.randint(50, 118) * s
        if x < w * .5:
            bh = min(bh, 100 * s)
        far.append(f"M{x:.0f} {base}v{-bh:.0f}h{bw:.0f}v{bh:.0f}z")
        x += bw
    x = -10.0
    tower = w * .73
    while x < w:
        bw, bh = rnd.choice((44, 56, 68)) * s, rnd.randint(46, 150) * s
        if abs(x + bw / 2 - tower) < 80 * s:
            bh = rnd.randint(26, 44) * s
        elif x < w * .5:  # keep the sky clear behind the tagline
            bh = min(bh, 84 * s)
        top = base - bh
        near.append(f"M{x:.0f} {base}V{top:.0f}h{bw:.0f}V{base}z")
        if rnd.random() < .3 and bh > 80 * s:
            near.append(f"M{x + bw / 2 - 1.5 * s:.1f} {top:.0f}v{-24 * s:.0f}h{3 * s}v{24 * s:.0f}z")
        yy = top + 12 * s
        while yy < base - 12 * s:
            xx = x + 8 * s
            while xx < x + bw - 9 * s:
                if rnd.random() < .42:
                    lit.append((xx, yy))
                xx += 11 * s
            yy += 14 * s
        x += bw + rnd.choice((0, 0, 5)) * s
    win = lambda pts: "".join(f"M{a:.0f} {b:.0f}h{5 * s:.0f}v{7 * s:.0f}h{-5 * s:.0f}z" for a, b in pts)
    groups = [lit[i::5] for i in range(5)]
    t, b = tower, base
    cn = (
        f'<g fill="{NIGHT}"><path d="M{t - 13 * s} {b}C{t - 6 * s} {b - 90 * s} {t - 5 * s} {b - 160 * s} {t - 4 * s} {b - 226 * s}h{8 * s}C{t + 5 * s} {b - 160 * s} {t + 6 * s} {b - 90 * s} {t + 13 * s} {b}z"/>'
        f'<path d="M{t - 9 * s} {b - 212 * s}L{t - 25 * s} {b - 226 * s}Q{t - 27 * s} {b - 238 * s} {t - 17 * s} {b - 242 * s}H{t + 17 * s}Q{t + 27 * s} {b - 238 * s} {t + 25 * s} {b - 226 * s}L{t + 9 * s} {b - 212 * s}z"/>'
        f'<path d="M{t - 4 * s} {b - 240 * s}h{8 * s}l{-1.5 * s} {-48 * s}h{-5 * s}z"/><ellipse cx="{t}" cy="{b - 290 * s}" rx="{8 * s}" ry="{5 * s}"/>'
        f'<path d="M{t - 2 * s} {b - 292 * s}L{t} {b - 356 * s}L{t + 2 * s} {b - 292 * s}z"/></g>'
        f'<path d="M{t - 22 * s} {b - 230 * s}H{t + 22 * s}" stroke="{AMBER}" stroke-width="{3 * s}" stroke-dasharray="{4 * s} {3 * s}"/>'
        f'<circle class="beacon" cx="{t}" cy="{b - 354 * s}" r="{4 * s}" fill="#ff4545"/>'
    )
    dome = f'<path d="M{t + 34 * s} {b}V{b - 28 * s}Q{t + 84 * s} {b - 74 * s} {t + 134 * s} {b - 28 * s}V{b}z" fill="#1c2f55"/><path d="M{t + 38 * s} {b - 28 * s}Q{t + 84 * s} {b - 68 * s} {t + 100 * s} {b - 58 * s}" fill="none" stroke="{CORAL}" stroke-width="{2.5 * s}" opacity=".8"/>'
    return (
        f'<path d="{"".join(far)}" fill="#7d3f5c"/>' + cn + f'<path d="{"".join(near)}" fill="{NIGHT}"/>' + dome
        + "".join(f'<path class="w{i}" d="{win(g)}" fill="{AMBER}"/>' for i, g in enumerate(groups))
    )


def hero(name: str, w: int, h: int, s: float, base: float, big: int, lines: list[str], lead: int, tx: float, ty: float, gap: float) -> None:
    rnd = random.Random(16)
    stars = "".join(f'<circle class="s{i % 3}" cx="{rnd.randint(10, w - 10)}" cy="{rnd.randint(int(56 * s), int(h * .3))}" r="{rnd.choice((1.3, 1.8, 2.4))}"/>' for i in range(46))
    sun = w * .625
    water = "".join(
        f'<rect class="wv v{i % 3}" x="{sun - (150 - i * 9) * s + rnd.randint(-20, 20)}" y="{base + (12 + i * 12) * s:.0f}" width="{(300 - i * 18) * s:.0f}" height="{4 * s}" rx="{2 * s}" fill="{AMBER if i % 2 else CORAL}"/>'
        for i in range(int((h - base) / (12 * s)) - 1)
    )
    body = (
        f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".42" stop-color="#24406f"/><stop offset=".72" stop-color="#c25468"/><stop offset=".9" stop-color="{CORAL}"/><stop offset="1" stop-color="{AMBER}"/></linearGradient>'
        f'<linearGradient id="lake" x2="0" y2="1"><stop stop-color="#7a3a58"/><stop offset=".5" stop-color="#1d3158"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>'
        f'<radialGradient id="glow"><stop stop-color="#ffe2a0" stop-opacity=".85"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient></defs>'
        f'<rect width="{w}" height="{base}" fill="url(#sky)"/><g fill="#fff">{stars}</g>'
        f'<circle cx="{sun}" cy="{base - 112 * s}" r="{230 * s}" fill="url(#glow)"/><circle cx="{sun}" cy="{base - 112 * s}" r="{74 * s}" fill="#ffd98a"/>'
        f'<g class="cloud c1" fill="#ff9c86" opacity=".5"><rect x="{w * .36}" y="{base - 262 * s}" width="{250 * s}" height="{10 * s}" rx="{5 * s}"/><rect x="{w * .4}" y="{base - 246 * s}" width="{150 * s}" height="{7 * s}" rx="{3.5 * s}"/></g>'
        f'<g class="cloud c2" fill="#ffd0a8" opacity=".55"><rect x="{w * .6}" y="{base - 150 * s}" width="{200 * s}" height="{8 * s}" rx="{4 * s}"/><rect x="{w * .66}" y="{base - 136 * s}" width="{230 * s}" height="{6 * s}" rx="{3 * s}"/></g>'
        f'<g class="plane"><path d="M0 0l{-70 * s} {9 * s}" stroke="#fff" stroke-opacity=".35" stroke-width="{2 * s}"/><circle r="{3 * s}" fill="#fff"/></g>'
        + skyline(w, base, s, rnd)
        + f'<rect y="{base}" width="{w}" height="{h - base}" fill="url(#lake)"/>{water}'
        + f'<text class="d" x="{tx - big * .02}" y="{ty}" font-size="{big}" fill="{CREAM}">Zo Syed</text>'
        + "".join(f'<text class="t" x="{tx}" y="{ty + gap + i * lead * 1.35}" font-size="{lead}" fill="#fff">{t}</text>' for i, t in enumerate(lines))
        + menubar(w, s)
    )
    css = (
        ".g{stroke-dasharray:100 200;animation:g1 7s ease-in-out infinite}.g2{animation-name:g2;animation-duration:9s}.g3{animation-name:g3;animation-duration:11s}"
        "@keyframes g1{0%,100%{stroke-dashoffset:70}20%{stroke-dashoffset:22}38%{stroke-dashoffset:48}60%{stroke-dashoffset:12}80%{stroke-dashoffset:58}}"
        "@keyframes g2{0%,100%{stroke-dashoffset:40}50%{stroke-dashoffset:24}}@keyframes g3{0%,100%{stroke-dashoffset:52}50%{stroke-dashoffset:38}}"
        ".ring{stroke-dasharray:72 200;animation:dr 12s ease-in-out infinite}.r2{stroke-dasharray:46 200;animation-delay:-4s}.r3{stroke-dasharray:88 200;animation-delay:-8s}"
        "@keyframes dr{0%,100%{stroke-dashoffset:0}50%{stroke-dashoffset:26}}"
        f".tuck{{animation:tk 9s ease-in-out infinite}}@keyframes tk{{0%,34%,96%,100%{{transform:none;opacity:.9}}46%,84%{{transform:translateX({70 * s}px);opacity:0}}}}"
        ".beacon{animation:bk 2s steps(1) infinite}@keyframes bk{50%{opacity:.15}}"
        ".s0,.w0{animation:tw 5s ease-in-out infinite}.s1,.w1{animation:tw 7s ease-in-out -3s infinite}.s2{animation:tw 9s ease-in-out -5s infinite}.w2{animation:tw 13s ease-in-out -6s infinite}"
        "@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}"
        f".cloud{{animation:cl 40s ease-in-out infinite alternate}}.c2{{animation-duration:55s;animation-direction:alternate-reverse}}@keyframes cl{{to{{transform:translateX({120 * s}px)}}}}"
        f".plane{{animation:pl 26s linear infinite}}@keyframes pl{{from{{transform:translate({-80 * s}px,{h * .36}px)}}to{{transform:translate({w + 100 * s}px,{h * .14}px)}}}}"
        f".wv{{animation:wv 4s ease-in-out infinite alternate;opacity:.75}}.v1{{animation-delay:-1.4s}}.v2{{animation-delay:-2.7s}}@keyframes wv{{to{{transform:translateX({26 * s}px);opacity:.3}}}}"
    )
    save(name, w, h, "Zo Syed. " + " ".join(lines) + " Toronto skyline at sunset.", css, body, "Zo Syed", "CPURAMSSD" + "".join(lines), int(26 * s))


# ---------------------------------------------------------------- project cards
W, H = 800, 460


def card(name: str, title: str, lines: tuple[str, ...], stack: str, bg: str, ink: str, soft: str, css: str, art: str, extra: str = "") -> None:
    text = "".join(f'<text class="t" x="40" y="{372 + i * 32}" font-size="25" fill="{ink}">{t}</text>' for i, t in enumerate(lines))
    body = (
        f'<rect width="{W}" height="{H}" fill="{bg}"/>{art}'
        f'<text class="d" x="38" y="326" font-size="66" fill="{ink}">{title}</text>{text}'
        f'<text class="t" x="40" y="{372 + len(lines) * 32 + 6}" font-size="20" fill="{soft}">{stack}</text>'
    )
    save(name, W, H, f"{title}: {' '.join(lines)}", css, body, title, "".join(lines) + stack + extra)


def finance() -> None:
    rows = "".join(f'<rect x="70" y="{78 + i * 26}" width="{w}" height="9" rx="4.5" fill="#0d5560" opacity=".45"/><rect x="246" y="{78 + i * 26}" width="44" height="9" rx="4.5" fill="#0d5560"/>' for i, w in enumerate((120, 92, 134, 80, 108)))
    pts = [(380, 216), (440, 190), (500, 200), (560, 146), (620, 156), (680, 92), (748, 50)]
    line = "M" + "L".join(f"{x} {y}" for x, y in pts)
    css = (
        ".scan{animation:sc 4s ease-in-out infinite alternate}@keyframes sc{to{transform:translateY(168px)}}"
        ".ln{stroke-dasharray:100;animation:ln 8s ease-in-out infinite}@keyframes ln{0%{stroke-dashoffset:100}45%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}"
        ".fill{animation:fl 8s ease-in-out infinite}@keyframes fl{0%,25%{opacity:0}50%,90%{opacity:1}100%{opacity:0}}"
    )
    art = (
        f'<path d="M50 0V236l13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11V0z" fill="#083f48" transform="translate(12 8)"/>'
        f'<path d="M50 0V236l13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11 13-11 13 11V0z" fill="{CREAM}"/>'
        f'<rect x="70" y="30" width="96" height="20" rx="4" fill="{CORAL}"/>{rows}'
        f'<g class="scan"><rect x="34" y="22" width="292" height="26" fill="{AMBER}" opacity=".3"/><rect x="34" y="46" width="292" height="4" rx="2" fill="{AMBER}"/></g>'
        f'<path d="M380 238H760" stroke="#fff" stroke-opacity=".25" stroke-width="3"/><path class="fill" d="{line}V238H380z" fill="{AMBER}" fill-opacity=".22"/>'
        f'<path class="ln" pathLength="100" d="{line}" fill="none" stroke="{AMBER}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    card("financial-recovery.svg", "Financial Recovery", ("Offline finance app with a local AI advisor", "and paystub OCR."), "React, Electron, Ollama, Tesseract", TEAL, "#fff", "#a9dbd9", css, art)


def usage() -> None:
    bars = [("Claude", "#f08a5d", 520, "a", 9), ("Codex", "#4a9eff", 380, "b", 12), ("Grok", "#cf86ec", 450, "c", 15)]
    css, art = "", '<defs><pattern id="hz" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="11" height="22" fill="#000" opacity=".38"/></pattern></defs>'
    for i, (n, c, w, k, dur) in enumerate(bars):
        y = 44 + i * 70
        art += (
            f'<text class="t" x="40" y="{y + 31}" font-size="26" fill="#fff">{n}</text><rect x="158" y="{y}" width="602" height="44" rx="22" fill="#fff" opacity=".1"/>'
            f'<clipPath id="k{k}"><rect x="158" y="{y}" width="602" height="44" rx="22"/></clipPath><g clip-path="url(#k{k})"><g class="b{k}"><rect x="-442" y="{y}" width="1202" height="44" rx="22" fill="{c}"/><rect x="-442" y="{y + 5}" width="1190" height="9" rx="4" fill="#fff" opacity=".28"/>'
            f'<rect class="h{k}" x="-442" y="{y}" width="1202" height="44" rx="22" fill="url(#hz)"/></g></g>'
        )
        css += (
            f".b{k}{{animation:d{k} {dur}s linear infinite}}.h{k}{{animation:z{k} {dur}s linear infinite}}"
            f"@keyframes d{k}{{0%{{transform:translateX({w - 602}px)}}70%{{transform:translateX(-540px)}}76%,84%{{transform:none}}100%{{transform:translateX({w - 602}px)}}}}"
            f"@keyframes z{k}{{0%,48%{{opacity:0}}54%,70%{{opacity:1}}74%,100%{{opacity:0}}}}"
        )
    card("ai-usage.svg", "AI Usage", ("How much of each AI limit you have left,", "in your Mac menu bar."), "Swift, WidgetKit, Python", "#14305a", "#fff", "#a9c4ec", css, art, "ClaudeCodexGrok")


def gauge() -> None:
    cx, cy = 400, 262
    ticks = "".join(
        f'<path d="M{cx + 176 * math.cos(math.radians(a)):.1f} {cy + 176 * math.sin(math.radians(a)):.1f}L{cx + (150 if i % 2 else 138) * math.cos(math.radians(a)):.1f} {cy + (150 if i % 2 else 138) * math.sin(math.radians(a)):.1f}" stroke="{"#ff4b3e" if a > 325 else CREAM}" stroke-width="{4 if i % 2 else 7}" stroke-linecap="round"/>'
        for i, a in enumerate(range(180, 361, 12))
    )
    small = ""
    for x, lab, k in ((112, "RAM", 2), (688, "SSD", 3)):
        d = arc(x, 164, 62, 150, 390)
        small += f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".15" stroke-width="16" stroke-linecap="round"/><path class="m m{k}" d="{d}" pathLength="100" fill="none" stroke="{AMBER if k == 2 else "#8fdc6a"}" stroke-width="16" stroke-linecap="round"/><text class="t" x="{x}" y="173" font-size="26" fill="#fff" text-anchor="middle">{lab}</text>'
    css = (
        f".nd{{transform-origin:{cx}px {cy}px;animation:nd 6s cubic-bezier(.45,.05,.3,1) infinite}}"
        "@keyframes nd{0%,100%{transform:rotate(12deg)}14%{transform:rotate(96deg)}22%{transform:rotate(74deg)}40%{transform:rotate(138deg)}47%{transform:rotate(118deg)}62%{transform:rotate(171deg)}65%{transform:rotate(166deg)}68%{transform:rotate(172deg)}71%{transform:rotate(167deg)}74%{transform:rotate(171deg)}}"
        ".red{animation:rd 6s linear infinite}@keyframes rd{0%,57%,80%,100%{opacity:.35}62%,75%{opacity:1}}"
        ".m{stroke-dasharray:100 200;animation:m2 8s ease-in-out infinite}.m3{animation:m3 10s ease-in-out infinite}@keyframes m2{0%,100%{stroke-dashoffset:44}50%{stroke-dashoffset:22}}@keyframes m3{0%,100%{stroke-dashoffset:58}50%{stroke-dashoffset:36}}"
    )
    art = (
        f'<path d="M{cx - 222} {cy}A222 222 0 0 1 {cx + 222} {cy}z" fill="#1c0c18"/><path d="M{cx - 212} {cy}A212 212 0 0 1 {cx + 212} {cy}" fill="none" stroke="#8d4a63" stroke-width="6"/>'
        f'<path class="red" d="{arc(cx, cy, 194, 325, 360)}" fill="none" stroke="#ff4b3e" stroke-width="16"/>{ticks}'
        f'<text class="t" x="{cx}" y="{cy - 68}" font-size="28" fill="{CREAM}" text-anchor="middle">CPU</text>'
        f'<g class="nd"><path d="M{cx + 24} {cy - 8}L{cx - 164} {cy - 2}v4L{cx + 24} {cy + 8}z" fill="{CORAL}"/></g><circle cx="{cx}" cy="{cy}" r="26" fill="#3a1a2c"/><circle cx="{cx}" cy="{cy}" r="12" fill="{CREAM}"/>'
        f'<rect y="{cy}" width="{W}" height="{H - cy}" fill="#4a1f38"/>{small}'
    )
    card("revgauge.svg", "RevGauge", ("Car gauges for your Mac. See what's eating", "it, then quit it in one click."), "Swift, AppKit", "#4a1f38", "#fff", "#e3b3c4", css, art, "CPURAMSSD")


def tuck() -> None:
    icons = ""
    shapes = ['<circle r="19"/>', '<rect x="-18" y="-16" width="36" height="32" rx="9"/>', '<path d="M-19 16L0-18L19 16z"/>', '<path d="M-18 0h36M0-18v36" stroke="#14233f" stroke-width="11" stroke-linecap="round"/>', '<path d="M-17-14H17V7H3L-8 18V7H-17z"/>', '<rect x="-7" y="-19" width="14" height="38" rx="7"/>']
    for i, s in enumerate(shapes):
        icons += f'<g transform="translate({430 - i * 62} 66)"><g class="i" style="animation-delay:{i * .1:.1f}s" fill="#14233f">{s}</g></g>'
    rows = ""
    for i, (w, c, on) in enumerate(((150, CORAL, 1), (112, TEAL, 0), (176, "#4a1f38", 1))):
        y = 146 + i * 42
        knob = f'<rect x="688" y="{y - 14}" width="52" height="28" rx="14" fill="{TEAL if on else "#c9b99e"}"/><circle cx="{726 if on else 702}" cy="{y}" r="11" fill="#fff"/>'
        if i == 1:
            knob = f'<rect x="688" y="{y - 14}" width="52" height="28" rx="14" fill="#c9b99e"/><rect class="on" x="688" y="{y - 14}" width="52" height="28" rx="14" fill="{TEAL}"/><circle class="kn" cx="702" cy="{y}" r="11" fill="#fff"/>'
        rows += f'<rect x="478" y="{y - 13}" width="26" height="26" rx="7" fill="{c}"/><rect x="518" y="{y - 6}" width="{w * .8}" height="12" rx="6" fill="#14233f" opacity=".55"/>{knob}'
    css = (
        ".i{animation:tk 8s cubic-bezier(.6,0,.3,1) infinite}@keyframes tk{0%,22%,94%,100%{transform:none;opacity:1}36%,80%{transform:translateX(90px) scale(.3);opacity:0}}"
        ".ch{animation:ch 8s ease-in-out infinite}@keyframes ch{0%,28%,100%{transform:none}34%{transform:translateX(9px)}40%{transform:none}}"
        ".on{animation:on 8s linear infinite}@keyframes on{0%,50%,92%,100%{opacity:0}54%,88%{opacity:1}}.kn{animation:kn 8s ease-in-out infinite}@keyframes kn{0%,50%,92%,100%{transform:none}54%,88%{transform:translateX(24px)}}"
    )
    art = (
        f'<rect y="0" width="{W}" height="262" fill="#ffc15e"/><rect x="40" y="26" width="720" height="80" rx="20" fill="#fff4de"/>{icons}'
        f'<g class="ch"><path d="M500 50l-16 16 16 16" fill="none" stroke="{CORAL}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>'
        f'<circle cx="556" cy="66" r="18" fill="none" stroke="{TEAL}" stroke-width="8"/><circle cx="614" cy="66" r="18" fill="none" stroke="{CORAL}" stroke-width="8"/><rect x="654" y="54" width="84" height="24" rx="8" fill="#14233f"/>'
        f'<rect x="456" y="118" width="304" height="140" rx="18" fill="#c97f1e" opacity=".5" transform="translate(6 8)"/><rect x="456" y="118" width="304" height="140" rx="18" fill="#fff4de"/>{rows}'
        f''
    )
    card("tuck.svg", "Tuck", ("Hides the menu bar icons you don't use.", "One switch per app."), "Swift, SwiftUI", "#ffc15e", "#14233f", "#5d3d0c", css, art)


def fullstack() -> None:
    def disk(y: int, c: str) -> str:
        return f'<path d="M632 {y}v30a64 20 0 0 0 128 0v-30z" fill="{c}"/><ellipse cx="696" cy="{y}" rx="64" ry="20" fill="#ffd9a0"/>'
    css = (
        ".p{animation:p1 4s linear infinite}.q{animation:p2 4s linear infinite}"
        "@keyframes p1{0%{transform:none;opacity:0}5%{opacity:1}40%{transform:translateX(330px);opacity:1}45%,100%{transform:translateX(330px);opacity:0}}"
        "@keyframes p2{0%,50%{transform:none;opacity:0}55%{opacity:1}90%{transform:translateX(-330px);opacity:1}100%{transform:translateX(-330px);opacity:0}}"
        ".u{animation:u 4s ease-in-out infinite}@keyframes u{0%,86%{opacity:.25}94%,100%{opacity:1}}.lk{animation:lk 4s ease-in-out infinite}@keyframes lk{0%,18%,34%,100%{transform:none}24%{transform:translateY(-8px)}}"
    )
    art = (
        f'<rect x="48" y="44" width="246" height="190" rx="16" fill="#a93b27" transform="translate(8 10)"/><rect x="48" y="44" width="246" height="190" rx="16" fill="{CREAM}"/><path d="M48 60a16 16 0 0 1 16-16H278a16 16 0 0 1 16 16V78H48z" fill="{NIGHT}"/>'
        f'<circle cx="68" cy="61" r="5" fill="{CORAL}"/><circle cx="86" cy="61" r="5" fill="{AMBER}"/><circle cx="104" cy="61" r="5" fill="#8fdc6a"/>'
        f'<g class="u" fill="{TEAL}"><rect x="68" y="98" width="96" height="62" rx="8"/><rect x="178" y="98" width="96" height="62" rx="8" fill="{AMBER}"/><rect x="68" y="176" width="206" height="12" rx="6"/><rect x="68" y="200" width="140" height="12" rx="6"/></g>'
        f'<path d="M294 122H632M632 170H294" stroke="#fff" stroke-opacity=".45" stroke-width="4" stroke-dasharray="2 12" stroke-linecap="round"/>'
        f'<circle class="p" cx="298" cy="122" r="10" fill="#fff"/><circle class="q" cx="628" cy="170" r="10" fill="{AMBER}"/>'
        f'<rect x="410" y="92" width="112" height="112" rx="24" fill="{NIGHT}"/><g class="lk"><path d="M450 142v-14a16 16 0 0 1 32 0v14" fill="none" stroke="{AMBER}" stroke-width="8"/></g><rect x="440" y="140" width="52" height="40" rx="9" fill="{AMBER}"/><circle cx="466" cy="160" r="6" fill="{NIGHT}"/>'
        + disk(182, "#8d2b1a") + disk(136, "#a93b27") + disk(90, "#8d2b1a")
    )
    card("fullstack-platform.svg", "Full-Stack Platform", ("Portfolio CMS with JWT auth, admin roles,", "a REST API and automated deploys."), "Next.js, Express, MongoDB, Docker", "#e0523a", "#fff", "#ffdccf", css, art)


def portfolio() -> None:
    page = ""
    for i, c in enumerate((CORAL, TEAL, AMBER, CORAL)):
        y = 92 + i * 210
        page += (
            f'<rect x="250" y="{y}" width="300" height="118" rx="12" fill="{c}"/><circle cx="{330 + i * 50}" cy="{y + 48}" r="24" fill="{CREAM}"/><path d="M250 {y + 106}l80-46 60 32 70-50 90 64v0a12 12 0 0 1-12 12H262a12 12 0 0 1-12-12z" fill="{NIGHT}" opacity=".55"/>'
            f'<rect x="250" y="{y + 134}" width="190" height="14" rx="7" fill="{NIGHT}"/><rect x="250" y="{y + 160}" width="270" height="9" rx="4.5" fill="{NIGHT}" opacity=".35"/>'
        )
    css = (
        ".pg{animation:pg 12s cubic-bezier(.6,0,.2,1) infinite}@keyframes pg{0%,20%{transform:none}30%,52%{transform:translateY(-210px)}62%,84%{transform:translateY(-420px)}100%{transform:translateY(-630px)}}"
        ".cu{animation:cu 12s ease-in-out infinite}@keyframes cu{0%,100%{transform:none}25%{transform:translate(-50px,-26px)}58%{transform:translate(28px,-50px)}80%{transform:translate(-20px,10px)}}"
    )
    art = (
        f'<circle cx="664" cy="84" r="150" fill="{AMBER}"/><path d="M0 262V190Q120 120 260 176T540 160T800 190V262z" fill="#f0c98d"/>'
        f'<rect x="222" y="34" width="356" height="260" rx="18" fill="#c99a5c" transform="translate(10 8)"/><clipPath id="vp"><rect x="222" y="72" width="356" height="200"/></clipPath>'
        f'<rect x="222" y="34" width="356" height="260" rx="18" fill="#fffaf0"/><path d="M222 52a18 18 0 0 1 18-18H560a18 18 0 0 1 18 18V72H222z" fill="{NIGHT}"/><circle cx="244" cy="53" r="5" fill="{CORAL}"/><circle cx="262" cy="53" r="5" fill="{AMBER}"/><circle cx="280" cy="53" r="5" fill="#8fdc6a"/>'
        f'<g clip-path="url(#vp)"><g class="pg">{page}</g></g><rect y="262" width="{W}" height="198" fill="{CREAM}"/>'
        f'<g class="cu"><path d="M560 190l0 46 12-11 9 20 11-5-9-20h16z" fill="{NIGHT}" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></g>'
    )
    card("personal-portfolio.svg", "Personal Portfolio", ("My site: projects, education, services", "and how to reach me."), "Next.js, React, TypeScript, Vercel", CREAM, NIGHT, "#7b5a2c", css, art)


def friday(name: str, w: int, h: int, x0: float, mid: float, step: float, size: int, lines: tuple[str, ...]) -> None:
    rnd, bars, n = random.Random(4), "", 40
    for i in range(n):
        env = math.sin(math.pi * (i + .5) / n) ** 1.3
        bh = 14 + env * rnd.randint(140, 210)
        c = (AMBER, CORAL, "#ff927a")[i % 3]
        bars += f'<rect class="v" style="animation-delay:{-abs(i - n / 2) * .11 - rnd.random() * .5:.2f}s;animation-duration:{1.1 + rnd.random() * .7:.2f}s" x="{x0 + i * step:.0f}" y="{mid - bh / 2:.0f}" width="8" height="{bh:.0f}" rx="4" fill="{c}"/>'
    css = ".v{transform-box:fill-box;transform-origin:center;animation:v 1.4s ease-in-out infinite alternate}@keyframes v{from{transform:scaleY(.16)}to{transform:scaleY(1)}}"
    body = f'<rect width="{w}" height="{h}" fill="{NIGHT}"/>{bars}<text class="d" x="42" y="112" font-size="96" fill="{CREAM}">Friday</text>' + "".join(f'<text class="t" x="44" y="{116 + size * 1.9 + i * size * 1.38:.0f}" font-size="{size}" fill="#fff">{t}</text>' for i, t in enumerate(lines))
    save(name, w, h, "Friday: " + " ".join(lines), css, body, "Friday", "".join(lines))


hero("hero.svg", 1200, 620, 1.1, 510, 180, ["I build apps that run on your own machine.", "Software Engineering (AI) student in Toronto."], 28, 56, 214, 78)
hero("hero-phone.svg", 720, 860, 1.25, 730, 190, ["I build apps that run on", "your own machine."], 40, 40, 256, 96)
finance(); usage(); gauge(); tuck(); fullstack(); portfolio()
friday("friday.svg", 1200, 300, 610, 150, 14, 26, ("My own voice assistant, running on my PC.", "Wake word, speech to text, a spoken reply,", "and a searchable memory of my notes."))
friday("friday-phone.svg", 720, 540, 44, 408, 16, 32, ("My own voice assistant, running on my PC.", "Wake word, speech to text, a spoken reply,", "and a searchable memory of my notes."))
