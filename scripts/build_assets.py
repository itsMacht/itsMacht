"""Generates the profile README's SVG cards (light + dark).

Fonts are subset per SVG and embedded as base64 WOFF2, so the cards render with
real typography inside GitHub's <img> sandbox.

Setup (once):  npm i @fontsource/geist-sans @fontsource/geist-mono
               pip install pillow fonttools brotli
Run:           FONTS=path/to/node_modules/@fontsource python3 scripts/build_assets.py
"""
import base64, html, io, os, re
from fontTools.ttLib import TTFont
from fontTools import subset
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
FS = os.environ.get("FONTS", "node_modules/@fontsource")

FONTS = {
    "disp": f"{FS}/geist-sans/files/geist-sans-latin-600-normal.woff2",
    "lead": f"{FS}/geist-sans/files/geist-sans-latin-400-normal.woff2",
    "sans": f"{FS}/geist-sans/files/geist-sans-latin-400-normal.woff2",
    "sans-m": f"{FS}/geist-sans/files/geist-sans-latin-500-normal.woff2",
    "mono": f"{FS}/geist-mono/files/geist-mono-latin-400-normal.woff2",
    "mono-m": f"{FS}/geist-mono/files/geist-mono-latin-500-normal.woff2",
}
FAMILY = {  # css family, weight, style
    "disp": ("GS", 600, "normal"), "lead": ("GS", 400, "normal"),
    "sans": ("GS", 400, "normal"), "sans-m": ("GS", 500, "normal"),
    "mono": ("GM", 400, "normal"), "mono-m": ("GM", 500, "normal"),
}
_tt = {}
def tt(k):
    if k not in _tt: _tt[k] = TTFont(FONTS[k])
    return _tt[k]

def measure(s, font, size):
    f = tt(font); cmap = f.getBestCmap(); hm = f["hmtx"]; upm = f["head"].unitsPerEm
    return sum(hm[cmap.get(ord(c), cmap[32])][0] for c in s) * size / upm

def wrap(s, font, size, width):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if measure(t, font, size) > width and cur: out.append(cur); cur = w
        else: cur = t
    return out + [cur]

THEMES = {
    "dark":  dict(card="#111419", line="#252a32", ink="#efede7", body="#b9bcc3", muted="#858b95", faint="#4d535d", accent="#ff5a36", tile="#181c22"),
    "light": dict(card="#fbfaf6", line="#e4e1d9", ink="#151619", body="#45474d", muted="#6d7078", faint="#b2b3b6", accent="#e8431f", tile="#f1efe8"),
}

class SVG:
    """Collects markup; tracks which characters each font needs."""
    def __init__(s, w, h, title, desc):
        s.w, s.h, s.title, s.desc, s.parts, s.used, s.css = w, h, title, desc, [], {}, ""
    def add(s, x): s.parts.append(x)
    def text(s, x, y, txt, font, size, fill, anchor="start", extra="", ls=None):
        fam, wt, st = FAMILY[font]
        s.used.setdefault(font, set()).update(txt)
        l = f' letter-spacing="{ls}"' if ls is not None else ""
        s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="{wt}" font-style="{st}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{l} {extra}>{html.escape(txt)}</text>')
    def chars(s, font, txt): s.used.setdefault(font, set()).update(txt)
    def render(s):
        faces = []
        for k, chars in s.used.items():
            opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "liga"]
            f = TTFont(FONTS[k]); sub = subset.Subsetter(opts)
            sub.populate(text="".join(chars) + " "); sub.subset(f)
            buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
            fam, wt, st = FAMILY[k]
            faces.append(f"@font-face{{font-family:{fam};font-weight:{wt};font-style:{st};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-labelledby="t d">'
                f'<title id="t">{html.escape(s.title)}</title><desc id="d">{html.escape(s.desc)}</desc>'
                f'<style>{"".join(faces)}{s.css}</style>' + "".join(s.parts) + "</svg>\n")

def card_bg(s, T, r=14):
    s.add(f'<rect x=".5" y=".5" width="{s.w-1}" height="{s.h-1}" rx="{r}" fill="{T["card"]}" stroke="{T["line"]}"/>')

def jpeg_b64(path, ratio, width, anchor="top"):
    im = Image.open(path).convert("RGB"); W, H = im.size
    if W / H > ratio:
        nw = int(H * ratio); x0 = (W - nw) // 2; im = im.crop((x0, 0, x0 + nw, H))
    else:
        nh = int(W / ratio); y0 = 0 if anchor == "top" else (H - nh) // 2; im = im.crop((0, y0, W, y0 + nh))
    im = im.resize((width, int(width / ratio)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode()

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}.lt,.fu,.dt,.cy.c0{opacity:1!important;transform:none!important}}"

# ---------------------------------------------------------------- hero
def hero(T, mode):
    s = SVG(900, 440, "Macht — Data Analyst & BI Developer",
            "Turns operational data into trusted decisions. A chart draws itself from week 1 to week 12 while a ticker lists the toolkit.")
    card_bg(s, T, 16)
    s.add(f'<clipPath id="cc"><rect x="1" y="1" width="898" height="438" rx="15"/></clipPath>')
    # top rule
    s.text(48, 56, "ITSMACHT", "mono-m", 11, T["ink"], ls=2)
    s.text(122, 56, "/ PORTFOLIO", "mono", 11, T["muted"], ls=2)
    s.text(852, 56, "DATA · BI · PRODUCT", "mono", 11, T["muted"], "end", ls=2)
    s.add(f'<path d="M48 74H852" stroke="{T["line"]}"/>')
    # name + statement
    # name: letters rise in one by one through a mask, a period pops, then an accent sweep repeats
    NAME, NS, NLS, NY = "Macht", 132, -6, 186
    s.add(f'<clipPath id="nm"><rect x="0" y="80" width="560" height="{NY-80+30}"/></clipPath>')
    s.add(f'<linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="-20" y2="0">'
          f'<stop offset="0" stop-color="{T["accent"]}" stop-opacity="0"/><stop offset=".5" stop-color="{T["accent"]}" stop-opacity=".9"/>'
          f'<stop offset="1" stop-color="{T["accent"]}" stop-opacity="0"/>'
          f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;820 0;820 0" keyTimes="0;.3;1" dur="7s" begin="1.8s" repeatCount="indefinite"/></linearGradient>')
    xs, x = [], 40
    for ch in NAME:
        xs.append(x); x += measure(ch, "disp", NS) + NLS
    s.add('<g clip-path="url(#nm)">')
    for i, (ch, lx) in enumerate(zip(NAME, xs)):
        s.text(lx, NY, ch, "disp", NS, T["ink"], extra=f'class="lt" style="animation-delay:{.15 + i * .08:.2f}s"')
    s.add("</g>")
    for ch, lx in zip(NAME, xs):
        s.text(lx, NY, ch, "disp", NS, "url(#sw)")
    s.add(f'<circle class="dt" cx="{x + 14:.1f}" cy="{NY - 11}" r="11" fill="{T["accent"]}"/>')
    s.text(48, 238, "turns operational data", "lead", 32, T["body"], ls=-.8, extra='class="fu" style="animation-delay:.7s"')
    s.add('<g class="fu" style="animation-delay:.85s">')
    s.text(48, 278, "into ", "lead", 32, T["body"], ls=-.8)
    s.text(48 + measure("into ", "lead", 32) - 4, 278, "trusted decisions.", "disp", 32, T["accent"], ls=-.8)
    s.add("</g>")
    s.text(48, 326, "Data Analyst & BI Developer", "sans-m", 15, T["ink"], extra='class="fu" style="animation-delay:1.05s"')
    s.css += (".lt{opacity:0;transform:translateY(70px);animation:rise 1s cubic-bezier(.2,.9,.2,1) forwards}"
              "@keyframes rise{to{opacity:1;transform:none}}"
              f".dt{{transform-box:fill-box;transform-origin:center;transform:scale(0);animation:pop .5s .75s cubic-bezier(.3,1.6,.5,1) forwards,blink 2.4s 2s ease-in-out infinite}}"
              "@keyframes pop{to{transform:scale(1)}}@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}"
              ".fu{opacity:0;animation:fu .8s ease forwards}@keyframes fu{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}")
    # cycling "now building"
    s.text(48, 352, "NOW BUILDING", "mono", 11, T["muted"], ls=1.5)
    names = ["Markvue — retail intelligence", "Score212 — live scores", "ReelNav — video controls"]
    x0 = 48 + measure("NOW BUILDING", "mono", 11) + 1.5 * 12 + 14
    for i, n in enumerate(names):
        s.text(x0, 352, "→ " + n, "mono", 11, T["ink"], extra=f'class="cy c{i}" opacity="0"', ls=.5)
    s.css += (".cy{animation:cy 9s infinite}.c1{animation-delay:3s}.c2{animation-delay:6s}"
              "@keyframes cy{0%{opacity:0}4%{opacity:1}30%{opacity:1}34%{opacity:0}100%{opacity:0}}")
    # chart
    cx0, cx1, cy0, cy1 = 560, 852, 112, 300
    vals = [30, 36, 33, 45, 41, 52, 49, 61, 58, 70, 76, 88]
    s.add(f'<rect x="{cx0-16}" y="{cy0-22}" width="{cx1-cx0+32}" height="{cy1-cy0+62}" rx="12" fill="{T["tile"]}"/>')
    s.text(cx0, cy0 - 2, "TRUST INDEX", "mono", 10, T["muted"], ls=1.5)
    s.text(cx1, cy0 - 2, "W01–W12", "mono", 10, T["muted"], "end", ls=1)
    top, bot = cy0 + 20, cy1 - 8
    for g in range(4):
        y = top + g * (bot - top) / 3
        s.add(f'<path d="M{cx0} {y:.1f}H{cx1}" stroke="{T["line"]}" stroke-dasharray="2 4"/>')
    pts = [(cx0 + i * (cx1 - cx0) / (len(vals) - 1), bot - v / 100 * (bot - top)) for i, v in enumerate(vals)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    L = sum(((pts[i+1][0]-pts[i][0])**2 + (pts[i+1][1]-pts[i][1])**2) ** .5 for i in range(len(pts)-1)) + 2
    s.add(f'<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{T["accent"]}" stop-opacity=".22"/><stop offset="1" stop-color="{T["accent"]}" stop-opacity="0"/></linearGradient>')
    s.add(f'<path class="ar" d="{d} L{cx1} {bot} L{cx0} {bot}Z" fill="url(#ar)"/>')
    s.add(f'<path class="ln" d="{d}" fill="none" stroke="{T["ink"]}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/>')
    lx, ly = pts[-1]
    s.add(f'<g class="pt"><circle cx="{lx:.1f}" cy="{ly:.1f}" r="9" fill="{T["accent"]}" opacity=".18"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="{T["accent"]}"/></g>')
    s.add(f'<g class="pt"><rect x="{lx-100:.1f}" y="{ly+14:.1f}" width="92" height="24" rx="5" fill="{T["card"]}" stroke="{T["line"]}"/>')
    s.text(lx - 54, ly + 30, "W12 · on target", "mono-m", 10, T["accent"], "middle")
    s.add("</g>")
    s.text(cx0, cy1 + 26, "raw weekly files", "mono", 10, T["muted"])
    s.text(cx1, cy1 + 26, "trusted report", "mono", 10, T["ink"], "end")
    s.css += (f".ln{{stroke-dasharray:{L:.0f};animation:ln 12s infinite cubic-bezier(.4,0,.2,1)}}"
              f"@keyframes ln{{0%{{stroke-dashoffset:{L:.0f}}}22%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:0}}}}"
              ".ar,.pt{animation:fd 12s infinite}@keyframes fd{0%,16%{opacity:0}26%,100%{opacity:1}}")
    # ticker
    s.add(f'<path d="M1 384H899" stroke="{T["line"]}"/>')
    tools = ["POWER BI", "DAX", "SQL", "EXCEL", "POWER QUERY", "PYTHON", "TYPESCRIPT", "POSTGRESQL", "SUPABASE", "JAVA", "CHROME EXTENSIONS"]
    parts, x = [], 0
    for rep in range(2):
        for t_ in tools:
            parts.append((x, t_, False)); x += measure(t_, "mono", 11) + 1.5 * len(t_) + 22
            parts.append((x, "/", True)); x += measure("/", "mono", 11) + 22
    span = x / 2
    s.add(f'<g clip-path="url(#cc)"><g class="tk">')
    for px, t_, acc in parts:
        s.text(px + 48, 417, t_, "mono", 11, T["accent"] if acc else T["muted"], ls=1.5)
    s.add("</g></g>")
    s.css += f".tk{{animation:tk 40s linear infinite}}@keyframes tk{{to{{transform:translateX(-{span:.1f}px)}}}}" + REDUCED
    return s

# ---------------------------------------------------------------- section heading
def heading(T, num, title, caption):
    s = SVG(900, 84, f"{num} {title}", caption)
    s.text(0, 50, num, "mono-m", 12, T["accent"], ls=1.5)
    s.text(40, 53, title, "disp", 30, T["ink"], ls=-1)
    s.text(900, 50, caption.upper(), "mono", 11, T["muted"], "end", ls=1.5)
    s.add(f'<path d="M0 76H900" stroke="{T["line"]}"/>')
    return s

def cta(s, T, x, y, label):
    s.text(x, y, label, "sans-m", 14, T["ink"])
    s.text(x + measure(label, "sans-m", 14) + 8, y, "→", "sans-m", 14, T["accent"])

def tags(s, T, x, y, items):
    s.text(x, y, "  ·  ".join(i.upper() for i in items), "mono", 10, T["muted"], ls=1.2)

# ---------------------------------------------------------------- project cards
def feature(T, img, kicker, title, sub, desc, tg, label):
    s = SVG(900, 380, f"{title} — {sub}", desc)
    card_bg(s, T)
    b = jpeg_b64(img, 1.6, 1040)
    s.add(f'<clipPath id="ic"><rect x="16" y="16" width="520" height="348" rx="9"/></clipPath>')
    s.add(f'<rect x="16" y="16" width="520" height="348" rx="9" fill="{T["tile"]}"/>')
    s.add(f'<image clip-path="url(#ic)" x="16" y="{16+(348-325)/2:.1f}" width="520" height="325" href="data:image/jpeg;base64,{b}"/>')
    s.add(f'<rect x="16.5" y="16.5" width="519" height="347" rx="8.5" fill="none" stroke="{T["line"]}"/>')
    x = 572
    s.text(x, 60, kicker, "mono-m", 11, T["accent"], ls=1.5)
    s.text(x - 2, 114, title, "disp", 44, T["ink"], ls=-2)
    s.text(x, 144, sub, "lead", 17, T["muted"])
    y = 186
    for ln in wrap(desc, "sans", 14, 296):
        s.text(x, y, ln, "sans", 14, T["body"]); y += 22
    tags(s, T, x, 318, tg)
    cta(s, T, x, 350, label)
    return s

def half(T, img, kicker, title, sub, desc, tg, label, anchor="top"):
    s = SVG(446, 520, f"{title} — {sub}", desc)
    card_bg(s, T)
    b = jpeg_b64(img, 1.6, 828, anchor)
    s.add(f'<clipPath id="ic"><rect x="16" y="16" width="414" height="259" rx="9"/></clipPath>')
    s.add(f'<image clip-path="url(#ic)" x="16" y="16" width="414" height="259" href="data:image/jpeg;base64,{b}"/>')
    s.add(f'<rect x="16.5" y="16.5" width="413" height="258" rx="8.5" fill="none" stroke="{T["line"]}"/>')
    x = 32
    s.text(x, 314, kicker, "mono-m", 11, T["accent"], ls=1.5)
    s.text(x - 1, 358, title, "disp", 32, T["ink"], ls=-1.2)
    s.text(x + measure(title, "disp", 32) - 1.2 * len(title) + 12, 358, sub, "lead", 15, T["muted"])
    y = 396
    for ln in wrap(desc, "sans", 14, 382)[:3]:
        s.text(x, y, ln, "sans", 14, T["body"]); y += 22
    tags(s, T, x, 474, tg)
    cta(s, T, x, 500, label)
    return s

def icon(path):
    def draw(s, T, x, y):
        b = base64.b64encode(open(path, "rb").read()).decode()
        s.add(f'<clipPath id="ik"><rect x="{x}" y="{y}" width="64" height="64" rx="15"/></clipPath>')
        s.add(f'<image clip-path="url(#ik)" x="{x}" y="{y}" width="64" height="64" href="data:image/png;base64,{b}"/>')
        s.add(f'<rect x="{x+.5}" y="{y+.5}" width="63" height="63" rx="14.5" fill="none" stroke="{T["line"]}"/>')
    return draw

def ext(T, mark, title, sub, desc, stats, label):
    s = SVG(446, 330, f"{title} — {sub}", desc)
    card_bg(s, T)
    mark(s, T, 32, 32)
    s.text(112, 60, "CHROME EXTENSION", "mono-m", 11, T["accent"], ls=1.5)
    s.text(111, 92, title, "disp", 30, T["ink"], ls=-1)
    s.text(32, 140, sub, "sans-m", 17, T["ink"], ls=-.3)
    y = 176
    for ln in wrap(desc, "sans", 14, 382)[:4]:
        s.text(32, y, ln, "sans", 14, T["body"]); y += 22
    s.add(f'<path d="M32 266H414" stroke="{T["line"]}"/>')
    s.text(32, 300, stats, "mono", 11, T["muted"], ls=1.2)
    s.text(414 - 22, 300, label, "sans-m", 14, T["ink"], "end")
    s.text(414, 300, "→", "sans-m", 14, T["accent"], "end")
    return s

# ---------------------------------------------------------------- method (pipeline)
def method(T):
    steps = [("Collect", "Excel · scrapers"), ("Clean", "Power Query"), ("Validate", "rules · checks"),
             ("Model", "star schema"), ("Analyze", "SQL · DAX"), ("Visualize", "Power BI"), ("Refresh", "scheduled")]
    s = SVG(900, 230, "Method: collect, clean, validate, model, analyze, visualize, refresh",
            "A pulse of data travels through seven stages, from raw weekly files to a refreshed, trusted report.")
    card_bg(s, T)
    n, x0, cy, D = len(steps), 84, 104, 8.0
    dx = (900 - 2 * x0) / (n - 1)
    s.text(32, 46, "raw_weekly_files/", "mono", 11, T["muted"], ls=.5)
    s.text(868, 46, "trusted_report.pbix", "mono", 11, T["ink"], "end", ls=.5)
    s.add(f'<path d="M{x0} {cy}H{900-x0}" stroke="{T["line"]}" stroke-width="2"/>')
    s.add(f'<path class="fl" d="M{x0} {cy}H{900-x0}" stroke="{T["accent"]}" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round"/>')
    for i, (lab, tool) in enumerate(steps):
        x = x0 + i * dx; b = i / (n - 1) * 0.8 * D
        s.add(f'<circle cx="{x:.1f}" cy="{cy}" r="18" fill="{T["card"]}" stroke="{T["line"]}" stroke-width="1.5">'
              f'<animate attributeName="stroke" values="{T["line"]};{T["accent"]};{T["line"]}" keyTimes="0;.05;.35" dur="{D}s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>')
        s.add(f'<circle cx="{x:.1f}" cy="{cy}" r="4" fill="{T["faint"]}">'
              f'<animate attributeName="fill" values="{T["faint"]};{T["accent"]};{T["faint"]}" keyTimes="0;.05;.35" dur="{D}s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>')
        s.text(x, cy + 48, lab, "sans-m", 16, T["ink"], "middle", ls=-.2)
        s.text(x, cy + 72, tool, "mono", 10, T["muted"], "middle", ls=.5)
        s.text(x, cy - 32, f"{i+1:02d}", "mono", 10, T["faint"], "middle")
    s.add(f'<circle r="5" fill="{T["accent"]}"><animateMotion dur="{D}s" repeatCount="indefinite" path="M{x0} {cy}H{900-x0}" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear"/></circle>')
    s.css += ".fl{animation:fl 1.2s linear infinite}@keyframes fl{to{stroke-dashoffset:-12}}" + REDUCED
    return s

# ---------------------------------------------------------------- toolkit
def toolkit(T):
    cols = [("Analyze", ["Power BI", "DAX", "Power Query", "Excel", "SQL"]),
            ("Build", ["TypeScript", "Python", "Java", "PostgreSQL", "Supabase"]),
            ("Ship", ["Chrome extensions", "Android apps", "Windows desktop", "SaaS prototypes", "Stakeholder exports"])]
    s = SVG(900, 250, "Toolkit", "Analyze: Power BI, DAX, Power Query, Excel, SQL. Build: TypeScript, Python, Java, PostgreSQL, Supabase. Ship: Chrome extensions, Android apps, Windows desktop, SaaS prototypes, stakeholder exports.")
    card_bg(s, T)
    w = (900 - 64) / 3
    for i, (h, items) in enumerate(cols):
        x = 32 + i * w
        if i: s.add(f'<path d="M{x-16:.1f} 32V218" stroke="{T["line"]}"/>')
        s.text(x, 52, f"{i+1:02d}", "mono-m", 11, T["accent"], ls=1.5)
        s.text(x + 30, 53, h, "disp", 18, T["ink"], ls=-.4)
        for j, it in enumerate(items):
            s.text(x, 98 + j * 28, it, "sans", 15, T["body"])
    return s

# ---------------------------------------------------------------- footer
def footer(T):
    s = SVG(900, 220, "Let's talk", "Reach Macht at mxcht.xyz or @itsMacht on X.")
    card_bg(s, T, 16)
    s.text(44, 104, "Have messy data?", "disp", 48, T["ink"], ls=-2.2)
    s.text(46, 150, "Let's make it trustworthy.", "disp", 28, T["accent"], ls=-1)
    s.text(856, 84, "MXCHT.XYZ", "mono-m", 12, T["ink"], "end", ls=2)
    s.text(856, 110, "X / @ITSMACHT", "mono-m", 12, T["ink"], "end", ls=2)
    s.text(856, 136, "GITHUB / ITSMACHT", "mono-m", 12, T["ink"], "end", ls=2)
    s.text(856, 182, "© 2026 · BUILT WITH SVG", "mono", 10, T["muted"], "end", ls=1.5)
    return s

def main():
    for mode, T in THEMES.items():
        out = {
            "hero": hero(T, mode),
            "h-work": heading(T, "01", "Selected work", "3 case studies"),
            "h-shipped": heading(T, "02", "Shipped", "live on the Chrome Web Store"),
            "h-method": heading(T, "03", "Method", "how a weekly file becomes a decision"),
            "h-toolkit": heading(T, "04", "Toolkit", "what I reach for"),
            "card-markvue": feature(T, f"{ROOT}/markvue-overview.png", "01 — RETAIL INTELLIGENCE", "Markvue", "a market-signal platform",
                "A B2B SaaS prototype that tracks public prices, promotions, campaigns, launches, share of voice and retailer coverage, then turns it all into reports teams can act on.",
                ["PostgreSQL", "Data quality", "Dashboards"], "View case study"),
            "card-workforce": half(T, f"{ROOT}/cheil-attendance-dashboard.png", "02 — OPERATIONS", "Field Workforce", "analytics",
                "Mobile promoter attendance with GPS and photo evidence, shift rules, exception monitoring, Excel exports and a secure analyst dashboard.",
                ["KPI design", "Data modeling", "Power BI"], "View case study"),
            "card-pocketpc": half(T, f"{ROOT}/assets/pocket-pc-preview.png", "03 — PRODUCT", "Pocket PC", "desktop, in reach",
                "A private-beta Windows + Android remote: live H.264 desktop streaming, touchpad and keyboard control, and one-tap shortcuts to PC apps.",
                ["Python", "Java", "Streaming"], "View case study", anchor="center"),
            "card-score212": ext(T, icon(f"{A}/icon-score212.png"), "Score212", "Live football, pinned to every tab.",
                "Live scores, fixtures, standings and news in a popup. Pin matches as floating panels across tabs and get alerts for goals, kickoffs, red cards and lineups. Basketball, tennis and UFC too.",
                "150+ USERS  ·  ★ 5.0", "Add to Chrome"),
            "card-reelnav": ext(T, icon(f"{A}/icon-reelnav.png"), "ReelNav", "The video controls Instagram forgot.",
                "A compact overlay for Instagram on desktop: seekable timeline, jump to an exact time, 10-second skips, 0.5×–2× speed, volume and keyboard shortcuts. Out of the way when you scroll.",
                "200+ USERS  ·  ★ 5.0", "Add to Chrome"),
            "method": method(T),
            "toolkit": toolkit(T),
            "footer": footer(T),
        }
        for name, svg in out.items():
            with open(f"{A}/{name}-{mode}.svg", "w") as f:
                f.write(svg.render())

if __name__ == "__main__":
    main()
