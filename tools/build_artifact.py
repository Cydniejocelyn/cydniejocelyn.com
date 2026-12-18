"""Fold the site into one self-contained file for the Artifact viewer.

The viewer's CSP allows no external hosts except Google Fonts, so images are
inlined as data URIs and the typefaces are linked from Google. A published
fragment carries no <meta charset>, so the output is pure ASCII: markup uses
numeric entities, and the stylesheet and script are folded, since entities are
not parsed inside <style> or <script>.

Nothing here changes a design decision. site.css and site.js go through whole.
"""
import base64, os, re, sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# `python3 build_artifact.py about` folds the about page instead of the home
# page. Asset paths there are ../assets, so they are normalised on the way in.
PAGE = (sys.argv[1] if len(sys.argv) > 1 else "home").lower()
PAGES = {
    "home":  ("index.html",       "cydnie-jocelyn.html",       "Cydnie Jocelyn"),
    "about": ("about/index.html", "cydnie-jocelyn-about.html", "About Cydnie Jocelyn"),
    "build": ("brand-strategy/index.html", "cydnie-jocelyn-build.html", "Work With Me"),
    "retreats": ("retreats/index.html", "cydnie-jocelyn-retreats.html", "Retreats"),
    # two levels down, so its asset paths are ../../assets rather than ../assets
    "greece":   ("retreats/greece/index.html", "cydnie-jocelyn-greece.html",
                 "Rise Into Her: The Greece Edition"),
    "gatlinburg": ("retreats/gatlinburg/index.html", "cydnie-jocelyn-gatlinburg.html",
                 "Wide Open: The Gatlinburg Edition"),
    "arizona":  ("retreats/arizona/index.html", "cydnie-jocelyn-arizona.html",
                 "Wild Canvas: The Arizona Edition"),
    "sounding": ("brand-strategy/strategy-session/index.html", "cydnie-jocelyn-sounding.html", "Strategy Session"),
    "letters":  ("newsletter/index.html", "cydnie-jocelyn-letters.html", "The Letters"),
    "contact":  ("contact/index.html", "cydnie-jocelyn-contact.html", "Contact"),
    "privacy":  ("privacy-policy/index.html", "cydnie-jocelyn-privacy.html", "Privacy Policy and Terms"),
    "questions": ("thequestions/index.html", "cydnie-jocelyn-questions.html", "The Questions"),
    "404": ("404.html", "cydnie-jocelyn-404.html", "Page Not Found"),
}
# The six city pages (tools/gen_cities.py, 5 October 2026), two levels down.
import sys as _sys; _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cities import CITIES as _CITIES
import html as _h
for _c in _CITIES:
    PAGES[_c["slug"]] = ("brand-strategy/%s/index.html" % _c["slug"], "cydnie-jocelyn-%s.html" % _c["slug"],
                         "Brand Strategy in " + _h.unescape(_c["label"]))
# The five retreat guides (tools/gen_retreat_places.py, 5 October 2026).
from retreat_places import PLACES as _PLACES
for _p in _PLACES:
    PAGES["wr-" + _p["slug"]] = ("womens-retreats/%s/index.html" % _p["slug"], "cydnie-jocelyn-wr-%s.html" % _p["slug"],
                                 _h.unescape(_p["label"]).replace("’", "'"))
if PAGE not in PAGES:
    raise SystemExit("unknown page %r, expected one of %s" % (PAGE, ", ".join(PAGES)))
SRCFILE, OUTFILE, TITLE = PAGES[PAGE]
OUT = os.path.join(SRC, "tools", OUTFILE)

html = open(os.path.join(SRC, SRCFILE), encoding="utf-8").read()
# ../../ first: replacing ../assets/ on the Greece page would leave a stray
# ../ in front of every path it just rewrote.
html = html.replace("../../assets/", "assets/").replace("../assets/", "assets/").replace('"/assets/', '"assets/').replace(" /assets/img", " assets/img")
css  = open(os.path.join(SRC, "assets/css/site.css"), encoding="utf-8").read()
# The rebuilt pages also load the shared luxury stylesheet.
if "css/lux.css" in html:
    css += "\n" + open(os.path.join(SRC, "assets/css/lux.css"), encoding="utf-8").read()
js   = open(os.path.join(SRC, "assets/js/site.js"), encoding="utf-8").read()

# A PAGE MAY CARRY A BODY CLASS AND ITS OWN <style>. The home page rebuilt
# on 25 September 2026 does both: every rule is scoped to `.hv2` and lives in
# a head <style>, not in site.css. So the body class is kept on a wrapper div
# and the page's own style blocks are folded in after the stylesheet.
_bm = re.search(r"<body([^>]*)>", html)
_bclass = re.search(r'class="([^"]*)"', _bm.group(1)) if _bm else None
body   = html[_bm.end():html.index("</body>")]
if _bclass:
    body = '<div class="%s">' % _bclass.group(1) + body + "</div>"
pagecss = "\n".join(re.findall(r"<style>(.*?)</style>", html[:html.index("</head>")], re.S))
# A PAGE MAY LEGITIMATELY HAVE NO JSON-LD, and this used to die on one.
# Same shape as the Google Fonts crash written up below: `.group(0)` on a
# regex that matched nothing. /retreats/gatlinburg/ is pre-launch, so its
# structured data is parked in a comment until booking opens, and there is
# no script to find. An artifact of a page with no schema is a correct
# artifact of that page, not an error.
_schema = re.search(r'<script type="application/ld\+json">.*?</script>', html, re.S)
schema = _schema.group(0) if _schema else ""

# THE FACES ARE SELF HOSTED NOW, AND THIS USED TO CRASH.
# This read the Google Fonts <link> out of the page. The site stopped having
# one: the faces were self hosted in session, and `_test.html` asserts that no
# third party font stylesheet is on the critical path. So the regex matched
# nothing, `.group(0)` raised AttributeError, and the artifact build died
# outright rather than falling back to anything.
#
# The woff2 files are inlined into the folded stylesheet instead. They have to
# be: `url(../fonts/...)` resolves to nothing inside an artifact, and the
# viewer's CSP admits no host but Google Fonts, so there is nowhere to fetch
# them from. About 107KB of font becomes about 143KB of base64, which is
# nothing against the images.
#
# Every face the stylesheet names is inlined, including latin-ext and the
# serif italic. Dropping the ext faces would silently lose the accented
# characters that `unicode-range` exists to serve.
FONTDIR = os.path.join(SRC, "assets/fonts")
def inline_font(m):
    name = m.group(1)
    path = os.path.join(FONTDIR, name)
    if not os.path.exists(path):
        raise SystemExit("artifact: stylesheet names a font that is not there: " + name)
    with open(path, "rb") as fh:
        return "url(data:font/woff2;base64,%s) format('woff2')" % base64.b64encode(fh.read()).decode()
fontcount = len(re.findall(r"url\(\.\./fonts/([^)]+\.woff2)\) format\('woff2'\)", css))
css = re.sub(r"url\(\.\./fonts/([^)]+\.woff2)\) format\('woff2'\)", inline_font, css)
if not fontcount:
    raise SystemExit("artifact: no self hosted @font-face found; has the stylesheet moved?")

# IMAGES REFERENCED FROM THE STYLESHEET, which the swap below never sees.
# `swap` only rewrites `src="assets/img/..."` in the markup. The ink wordmark
# is not an <img>: it is a `background-image` on `.brand-mark--ink`, so it was
# left as `url(../img/...)`, resolved to nothing in the artifact, and the
# header published with an empty space where the logo goes.
#
# It went unnoticed until the home hero became light. The ink mark only shows
# once `.hdr.is-surfaced` is set, which used to mean "scrolled past a dark
# hero"; now the top of the page is light and the header is surfaced from the
# first pixel, so the missing asset is the first thing on the page.
def inline_css_img(m):
    name = m.group(1)
    path = os.path.join(SRC, "assets/img", name)
    if not os.path.exists(path):
        raise SystemExit("artifact: stylesheet names an image that is not there: " + name)
    with open(path, "rb") as fh:
        return "url(data:image/webp;base64,%s)" % base64.b64encode(fh.read()).decode()

cssimg = len(re.findall(r"url\(\.\./img/([^)]+)\)", css))
css = re.sub(r"url\(\.\./img/([^)]+)\)", inline_css_img, css)


# Every image the page actually renders. Keys are matched as substrings of the
# src path, so they have to stay distinct from one another.
PICK = {
    # Home, rebuilt 25 September 2026. Full stems, so `logo-ink` cannot claim
    # `logo-teal` and the cutout cannot claim anything else.
    "home/cydnie-cutout":    "home/cydnie-cutout-1300.webp",
    "home/logo-ink":         "home/logo-ink-600.webp",
    "home/logo-teal":        "home/logo-teal-1200.webp",
    "home/logo-mist":        "home/logo-mist-600.webp",
    "home/cydnie-book":      "home/cydnie-book-1000.webp",
    "home/retreat-walk":     "home/retreat-walk-1000.webp",
    "home/retreat-together": "home/retreat-together-1000.webp",
    "cj-mark-mist":          "cj-mark-mist-800.webp",
    "wwm/hero-door":         "wwm/hero-door-1500.webp",
    "sounding/hero":         "sounding/hero-1500.webp",
    "home/band-door":        "home/band-door-1600.webp",
    "home/band-garden":      "home/band-garden-1600.webp",
    "mane-alchemist-desktop":  "work/mane-alchemist-desktop-1400.webp",
    "srs-performance-desktop": "work/srs-performance-desktop-1400.webp",
    "solyrey-desktop":         "work/solyrey-desktop-1400.webp",
    "reaching-shadow":    "reaching-shadow-632.webp",
    "cydnie-reading":     "cydnie-reading-1000.webp",
    # The hero plate changed in session twenty-seven: hero-line was retired
    # to assets/_unused/ and hero-rise, the rise band photograph cropped to
    # its water, took its place. A stale stem here is skipped, but the new
    # one being absent is fatal, which is how this was caught.
    "hero-rise":          "hero-rise-1400.webp",
    "cydnie-veil":        "cydnie-veil-1100.webp",
    "cydnie-hero":        "cydnie-hero-1000.webp",
    # About, 12 September: the rest of me and what held, from the shoot.
    "cydnie-sing":        "cydnie-sing-1000.webp",
    "cydnie-mug":         "cydnie-mug-600.webp",
    "cydnie-journal":     "cydnie-journal-600.webp",
    "cydnie-window":      "cydnie-window-1000.webp",
    "cydnie-writing":     "cydnie-writing-1000.webp",
    # A Sounding, 22 September.
    "cydnie-stand":       "cydnie-stand-1000.webp",
    "cydnie-page":        "cydnie-page-600.webp",
    "cydnie-direct":      "cydnie-direct-600.webp",
    "cydnie-work":        "cydnie-work-1400.webp",
    # The header portrait. 144 rather than 72 so the fold is sharp on a
    # retina screen at the 36px the bar renders it at.
    "cydnie-face":        "cydnie-face-144.webp",
    "layer-surface":      "layer-surface-1200.webp",
    "cydnie-reading":     "cydnie-reading-1000.webp",
    "armonia-arch":       "armonia-arch-900.webp",
    "mark-horiz-light":   "mark-horiz-light-800.webp",
    # the ink wordmark, for once the reader has surfaced. mark-horiz-dark is
    # the half submerged drawing and is no longer referenced by any page.
    "mark-horiz-ink":     "mark-horiz-ink-800.webp",
    # The Build's work block. Unused stems cost nothing: `data` is only ever
    # consumed by `swap`, which matches against the src actually in the markup.
    "mane-alchemist-mark":     "work/mane-alchemist-mark-900.webp",
    "mane-alchemist-screen":   "work/mane-alchemist-screen-500.webp",
    "srs-performance-mark":    "work/srs-performance-mark-900.webp",
    "srs-performance-screen":  "work/srs-performance-screen-500.webp",
    "solyrey-mark":            "work/solyrey-mark-900.webp",
    "solyrey-screen":          "work/solyrey-screen-500.webp",
    # The retreat pages. One resolution each, the 600 wide variant, because
    # these two pages carry twenty photographs between them and the artifact
    # inlines every one of them as base64. This list is exactly what the two
    # pages render: a stem here that no page uses keeps a file alive that
    # nothing needs, which is how 3.5MB of dead assets accumulated once.
    "retreat-steps":      "retreat-steps-1200.webp",
    "retreats/cr-horizon": "retreats/cr-horizon-600.webp",
    "retreats/cr-dusk":    "retreats/cr-dusk-1536.webp",
    "retreats/cr-room":    "retreats/cr-room-1200.webp",
    "retreats/cr-floor":   "retreats/cr-floor-1000.webp",
    "retreats/cr-sunset-group": "retreats/cr-sunset-group-1000.webp",
    "retreats/cr-move":    "retreats/cr-move-600.webp",
    "retreats/cr-zip":     "retreats/cr-zip-600.webp",
    "retreats/cr-table":   "retreats/cr-table-600.webp",
    "retreats/cr-sand":    "retreats/cr-sand-600.webp",
    "retreats/cr-surf":    "retreats/cr-surf-600.webp",
    "retreats/kris":       "retreats/kris-600.webp",
    "cydnie-greece":       "retreats/cydnie-greece-1000.webp",
    "melissa-poster":     "retreats/melissa-poster-405.webp",
    "greece/house":       "greece/house-1200.webp",
    "greece/drive":       "greece/drive-1200.webp",
    "greece/olive":       "greece/olive-600.webp",
    "greece/path":        "greece/path-600.webp",
    "greece/deck":        "greece/deck-600.webp",
    "greece/studio":      "greece/studio-600.webp",
    "greece/room":        "greece/room-600.webp",
    "greece/bath":        "greece/bath-600.webp",
    "greece/lounge":      "greece/lounge-600.webp",
    "greece/dining":      "greece/dining-600.webp",
    "greece/sauna":       "greece/sauna-600.webp",
    "greece/barrel":      "greece/barrel-600.webp",
    "greece/grounds":     "greece/grounds-600.webp",
    "greece/lawn":        "greece/lawn-600.webp",
    "greece/pool-view":   "greece/pool-view-600.webp",
    "greece/pool-":       "greece/pool-600.webp",
    "greece/dinner":      "greece/dinner-1200.webp",
    "greece/table":       "greece/table-600.webp",
    "greece/kitchen":     "greece/kitchen-600.webp",
    "greece/pergola":     "greece/pergola-600.webp",
    # Gatlinburg. Ten photographs of the house plus Kayla; Cydnie reuses the
    # standing retreat portrait the Greece page already folds.
    "gatlinburg/house-dusk":  "gatlinburg/house-dusk-1632.webp",
    "gatlinburg/house-dusk-portrait": "gatlinburg/house-dusk-portrait-834.webp",
    # Wild Canvas, 24 September. The hero is the great room; the portrait
    # crop shares its stem, so it is named first and more specifically.
    "arizona/great-room-portrait": "arizona/great-room-portrait-744.webp",
    "arizona/great-room":     "arizona/great-room-1450.webp",
    "arizona/kitchen":        "arizona/kitchen-1000.webp",
    "arizona/patio":          "arizona/patio-1000.webp",
    "arizona/lounge":         "arizona/lounge-1000.webp",
    "arizona/room-saguaro":   "arizona/room-saguaro-1000.webp",
    "arizona/room-palms":     "arizona/room-palms-1000.webp",
    "arizona/room-dusk":      "arizona/room-dusk-1000.webp",
    "arizona/bath":           "arizona/bath-1000.webp",
    "arizona/clarissa-face":  "arizona/clarissa-face-144.webp",
    "arizona/clarissa-piece": "arizona/clarissa-piece-1450.webp",
    "arizona/clarissa-":      "arizona/clarissa-1400.webp",
    # the second set, 24 September: the rest of the house. Every frame the
    # page shows is inlined at its largest size: she reviews from the
    # artifact, and a 600px tile stretched across a Retina screen is exactly
    # the blur she flagged on 24 September.
    "arizona/minigolf":       "arizona/minigolf-1702.webp",
    "arizona/bowling":        "arizona/bowling-1702.webp",
    "arizona/sauna-gym":      "arizona/sauna-gym-1702.webp",
    "arizona/games":          "arizona/games-1702.webp",
    "arizona/room-moon":      "arizona/room-moon-1702.webp",
    "arizona/table-bonsai":   "arizona/table-bonsai-1702.webp",
    "arizona/arcade":         "arizona/arcade-600.webp",
    "arizona/pool":           "arizona/pool-919.webp",
    "arizona/patio-dusk":     "arizona/patio-dusk-1702.webp",
    "arizona/bar-dusk":       "arizona/bar-dusk-1702.webp",
    "arizona/table-set-portrait": "arizona/table-set-portrait-848.webp",
    "arizona/table-set":      "arizona/table-set-1702.webp",
    "arizona/bath-white":     "arizona/bath-white-600.webp",
    "arizona/room-arizona":   "arizona/room-arizona-1702.webp",
    "arizona/room-teal":      "arizona/room-teal-1702.webp",
    "arizona/room-sports":    "arizona/room-sports-600.webp",
    "gatlinburg/deck-view":   "gatlinburg/deck-view-1654.webp",
    "gatlinburg/porch-swing": "gatlinburg/porch-swing-600.webp",
    "gatlinburg/porch-":      "gatlinburg/porch-600.webp",
    "gatlinburg/great-room":  "gatlinburg/great-room-600.webp",
    "gatlinburg/bar":         "gatlinburg/bar-600.webp",
    "gatlinburg/kitchen":     "gatlinburg/kitchen-600.webp",
    "gatlinburg/gym":         "gatlinburg/gym-600.webp",
    "gatlinburg/king-suite":  "gatlinburg/king-suite-600.webp",
    "gatlinburg/bunk-room":   "gatlinburg/bunk-room-600.webp",
    "gatlinburg/kayla":       "gatlinburg/kayla-600.webp",
    "gatlinburg/kayla-face":  "gatlinburg/kayla-face-144.webp",
    "gatlinburg/ridge":       "gatlinburg/ridge-600.webp",
    "gatlinburg/hot-tub-stone":   "gatlinburg/hot-tub-stone-600.webp",
    "gatlinburg/hot-tub":         "gatlinburg/hot-tub-600.webp",
    "gatlinburg/sunset":          "gatlinburg/sunset-600.webp",
    "gatlinburg/deck-table":      "gatlinburg/deck-table-600.webp",
    "gatlinburg/living":          "gatlinburg/living-600.webp",
    "gatlinburg/kitchen-wide":    "gatlinburg/kitchen-wide-600.webp",
    "gatlinburg/king-balcony":    "gatlinburg/king-balcony-600.webp",
    "gatlinburg/bedroom-ridge":   "gatlinburg/bedroom-ridge-600.webp",
    "gatlinburg/bunks-blue":      "gatlinburg/bunks-blue-600.webp",
    "gatlinburg/bath-round":      "gatlinburg/bath-round-600.webp",
    "gatlinburg/bath-double":     "gatlinburg/bath-double-600.webp",
    "gatlinburg/shower":          "gatlinburg/shower-600.webp",
    "gatlinburg/gym-wide":        "gatlinburg/gym-wide-600.webp",
    "gatlinburg/theater":         "gatlinburg/theater-600.webp",
    "gatlinburg/games":           "gatlinburg/games-600.webp",
}
# PICK covers every page this tool can fold, so most of it is irrelevant to
# whichever one is being built, and it goes stale as the site's assets move.
# It used to open all of them eagerly: on 29 August that made the whole build
# die on `reaching-shadow-632.webp`, an image no page renders any more.
#
# A stem whose file is gone is skipped rather than fatal. That is safe because
# `swap` records anything the page actually asks for and cannot find, and the
# check below turns that into a hard failure. A review artifact with a blank
# photograph in it is worse than one that refuses to build.
data, absent = {}, []
for stem, name in PICK.items():
    path = os.path.join(SRC, "assets/img", name)
    if not os.path.exists(path):
        absent.append(name)
        continue
    with open(path, "rb") as fh:
        data[stem] = "data:image/webp;base64," + base64.b64encode(fh.read()).decode()

# One resolution each, so srcset and sizes have nothing left to choose between.
# A <source> stripped of its srcset is ignored, and the <img> fallback stands.
body = re.sub(r'\s+srcset="[^"]*"', "", body)
body = re.sub(r'\s+sizes="[^"]*"', "", body)

missing = []
def swap(m):
    # Longest stem first. These are substring matches, so `greece/pool-`
    # would otherwise claim `greece/pool-view-600.webp` and both tiles would
    # show the same photograph.
    for stem in sorted(data, key=len, reverse=True):
        uri = data[stem]
        if stem in m.group(1):
            return 'src="%s"' % uri
    missing.append(m.group(1))
    return 'src=""'

body = re.sub(r'src="(assets/img/[^"]+)"', swap, body)

# THE LIGHTBOX READS `data-full`, AND IT WAS NEVER SWAPPED. Every gallery
# tile carries the path of its full size file; inside an artifact that path
# reaches nothing, so the tiles looked right and every one of them opened a
# broken picture. Caught on the Gatlinburg page, where twenty tiles made it
# obvious; the Greece artifact has had it all along. Same swap, and the same
# `missing` list catches a stem that is not inlined.
def swap_full(m):
    for stem in sorted(data, key=len, reverse=True):
        if stem in m.group(1):
            return 'data-full="%s"' % data[stem]
    missing.append(m.group(1))
    return 'data-full=""'

body = re.sub(r'data-full="(assets/img/[^"]+)"', swap_full, body)
# the asset links now carry a ?v= build id, so match past it
body = re.sub(r'<script src="assets/js/site\.js[^"]*" defer></script>', "", body)
# An artifact is one page, so a link to another page of the site has nothing
# to reach. Rewriting `/#retreat` to `#retreat` made twelve dead anchors that
# swallowed the click silently; absolute URLs at least say where they go.
SITE = "https://www.cydniejocelyn.com"

# EVERY PAGE IS ITS OWN ARTIFACT, and a link from one page to another is
# pointed at the other page's artifact, so the review copies are a site you
# can walk: open Home and the real menu, buttons and footer take you
# everywhere. A link to the page you are on becomes an anchor. On the real
# build these stay root relative; only the artifact is rewritten.
# 26 September 2026: all twelve pages mapped (was five, the rest dead).
ARTIFACT = {
    "/":                     "https://claude.ai/artifact/LudmMGuNGvWvzyvBQLN7o8",
    "/about/":               "https://claude.ai/artifact/U5FeRQ8KubcNP9v9wy8qQU",
    "/brand-strategy/":           "https://claude.ai/artifact/5wqFeCj6sFUxfKttPZf9th",
    "/brand-strategy/strategy-session/":          "https://claude.ai/artifact/DssHAcZhyTcejNQUjtQSJi",
    "/retreats/":            "https://claude.ai/artifact/HcXyuAjSzWWDLmSyyGdxvc",
    "/retreats/gatlinburg/": "https://claude.ai/artifact/Uq7dwHkKDjc5SLFcEKriG2",
    "/retreats/greece/":     "https://claude.ai/artifact/Ddv5rt41aiaKNLWyMX1Yi1",
    "/retreats/arizona/":    "https://claude.ai/artifact/CqN4Yqjfi4PTPWcMTQVrv8",
    "/newsletter/":         "https://claude.ai/artifact/3F2dBTGNjwk4mFqVKo8Mca",
    "/contact/":             "https://claude.ai/artifact/311SwvKLX8b6gMUnz4oZy5",
    "/privacy-policy/":      "https://claude.ai/artifact/Q6A5i8zhaB8wQ1ABhWyBKf",
    "/thequestions/":        "https://claude.ai/artifact/TvVACshSZnVCK8u5ixFhDR",
    # the six city pages, 5 October 2026
    "/brand-strategy/forest-lake/":  "https://claude.ai/artifact/RNqDeWiq4fXQ41sSqRx22D",
    "/brand-strategy/minneapolis/":  "https://claude.ai/artifact/NDUkK5eDgZFmH2qfRjzb3r",
    "/brand-strategy/saint-paul/":   "https://claude.ai/artifact/Pzm4QFCWQc9sVEu8SAFdDF",
    "/brand-strategy/stillwater/":   "https://claude.ai/artifact/QZQxLnoy2qf8pb7zB7ssTM",
    "/brand-strategy/blaine/":       "https://claude.ai/artifact/TmYV7cQjMDKNggZhjAJvgF",
    "/brand-strategy/chisago-city/": "https://claude.ai/artifact/TAg8aD9S4HsYVAooMtYEN8",
    # the five retreat guides, 5 October 2026
    "/womens-retreats/minnesota/":       "https://claude.ai/artifact/LJVzGJ3EppMCC4kpUqCZLR",
    "/womens-retreats/smoky-mountains/": "https://claude.ai/artifact/9ag18eQioLbbHV57oyCx61",
    "/womens-retreats/arizona/":         "https://claude.ai/artifact/7TEFoHsYXCahJSKNygeKfg",
    "/womens-retreats/wellness/":        "https://claude.ai/artifact/TqTAXLCRuCLdgpMdSc8R6b",
    "/womens-retreats/leadership/":      "https://claude.ai/artifact/4xvVxdw49s13TesCfw6ok2",
}
HERE = "/" + os.path.dirname(SRCFILE) + "/" if os.path.dirname(SRCFILE) else "/"

def _relink(m):
    path, frag = m.group(1), m.group(2) or ""
    if path not in ARTIFACT:
        return m.group(0)
    if path == HERE:
        return 'href="%s"' % (frag or "#main")
    return 'href="%s%s"' % (ARTIFACT[path], frag)
body = re.sub(r'href="(/[^"#]*)(#[^"]*)?"', _relink, body)
left = sorted(set(re.findall(r'href="(/(?!assets/)[^"]*)"', body)))
if left:
    print("unmapped internal links:", ", ".join(left))

entities = lambda t: "".join(c if ord(c) < 128 else "&#%d;" % ord(c) for c in t)
FOLD = {"—": "--", "–": "-", "’": "'", "‘": "'",
        "“": '"', "”": '"', "…": "...", "é": "e"}
def fold(t):
    for k, v in FOLD.items():
        t = t.replace(k, v)
    return "".join(c for c in t if ord(c) < 128)

body, schema = entities(body), entities(schema)
# SECTION LINKS INSIDE THE VIEWER, 26 September 2026. A review copy runs in
# the artifact viewer's frame: a link from another page arrives with its
# #section only after the page has drawn, and a same-page #link click is
# caught by the viewer, so neither scrolled (her report: "the footers don't
# scroll properly to the sections"). This does the scroll itself, clearing
# the sticky header. Review copies only; the real site uses the browser's
# own fragment scroll with scroll-padding-top.
js += r"""
;(function () {
  function offset() { var h = document.querySelector('.hv-hdr'); return h ? h.getBoundingClientRect().height + 16 : 88; }
  function go(id, smooth) {
    if (!id) return false;
    var el = document.getElementById(decodeURIComponent(id));
    if (!el) return false;
    window.scrollTo({ top: Math.max(0, el.getBoundingClientRect().top + window.pageYOffset - offset()), behavior: smooth ? 'smooth' : 'instant' });
    return true;
  }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented) return;
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = a.getAttribute('href').slice(1);
    if (id === '' || id === 'main') { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); return; }
    if (go(id, true)) e.preventDefault();
  });
  function fromHash() { go((location.hash || '').slice(1), false); }
  window.addEventListener('load', function () { fromHash(); setTimeout(fromHash, 500); });
  window.addEventListener('hashchange', fromHash);
})();
"""
css, js = fold(css) + "\n" + fold(pagecss), fold(js)

out = (
    "<title>" + TITLE + "</title>\n"
    # No preconnect and no font host. Every face is a data URI in the
    # stylesheet below, so the artifact reaches no external origin at all.
    + schema
    + "\n<style>\n" + css + "\n</style>\n"
    # the head script the body slice leaves behind. Without it .js-motion is
    # never set and every reveal rule sits inert, so the page arrives finished
    # rather than arriving.
    + '<script>document.documentElement.className += " js-motion";</script>\n'
    + body + "\n<script>\n" + js + "\n</script>\n"
)

open(OUT, "w", encoding="ascii").write(out)
print("built   %s  (%s)" % (OUT, PAGE))
print("size    %.2f MB" % (os.path.getsize(OUT) / 1024 / 1024))
print("ascii   %s" % all(ord(c) < 128 for c in out))
print("fonts   %d self hosted faces inlined" % fontcount)
print("cssimg  %d stylesheet image reference(s) inlined" % cssimg)
print("missing %s" % (missing or "none"))
print("skipped %d stale PICK entries" % len(absent))
if missing:
    raise SystemExit(
        "artifact: %d image(s) on this page could not be inlined and would "
        "publish blank:\n  %s\nAdd them to PICK, or point PICK at the "
        "resolution that still exists." % (len(missing), "\n  ".join(missing)))
