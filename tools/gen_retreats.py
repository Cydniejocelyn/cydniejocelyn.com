"""Retreats hub (/retreats/), rebuilt 25 September 2026 on the luxury system,
rewritten December 2026 for the 2027 season.

WHEN A RETREAT IS ADDED, ENDS, FILLS OR CHANGES PRICE: edit RETREATS below
and nothing else in the dates. Everything that names a date, a place or a
price on this page is built from that one list: the hero's "Next retreat",
the place names in the hero line, the date cards, the "what is included",
"where" and "cost" answers in the FAQ, the closing buttons, the page title,
the search description and the schema. A retreat whose end date has passed
drops off by itself the next time this script runs, and the hero moves on
to the next one that is booking. The script runs on your machine, not on
Vercel, so after a retreat ends: run it, check, push.

WHEN THE HERO PHOTO CHANGES: edit HERO. New frames are cut by
tools/retreats_hub_images.py; add the stem to PICK in build_artifact.py too.

To see the page as it will be on a later day without waiting for it:

    cd tools && RETREATS_TODAY=2027-04-20 python3 gen_retreats.py

(then run it again without the variable before you build or push).

Kept from the old page: every fact on the dates, the Costa Rica voices and
Melissa's video, the private retreats, the FAQ. No group-size numbers
anywhere on the site (27 Sep 2026, her decision). Retreats stay women only
(HANDOFF 53).

    cd tools && python3 gen_retreats.py
"""
import datetime, os, re
import lux_page as L

D = datetime.date
TODAY = D.fromisoformat(os.environ["RETREATS_TODAY"]) if os.environ.get("RETREATS_TODAY") else D.today()

URL = L.SITE + "/retreats/"
ARW = L.ARW
GREECE_WAIT = "https://clients.cydniejocelyn.com/public/6a21d07b6dcfbe3d85c663b6"
PRIVATE = "https://www.honeybook.com/widget/cydnie_jocelyn_collective_299013/cf_id/69fa33ac59c6a6842e88b725"

# ---------------------------------------------------------------------------
# THE HERO. Change the photo here when a new retreat has its own frames.
# "Five days" was dropped: Crete is eight. "A week" is true of every one.
HERO = {
    "display": "A week that is <em>entirely yours.</em>",
    "img": "cr-sunset-group", "w": 1000, "h": 1613,
    "alt": "Five women standing barefoot on a wet beach in Costa Rica at sunset, laughing",
    "where": "Costa Rica &middot; April 2026", "line": "The beach, after dinner",
}

# ---------------------------------------------------------------------------
# THE RETREATS, in date order. status: "open" (booking) or "full" (waitlist).
# prices: (label, [(last day of this rate or None, amount), ...]).
# A label of None prints as "<short> is $X" in the FAQ and not on the card.
RETREATS = [
    {
        "name": "Wide Open: The Gatlinburg Edition", "url": "/retreats/gatlinburg/",
        "start": D(2027, 4, 13), "end": D(2027, 4, 18), "when": "13&ndash;18 April 2027",
        "place": "Gatlinburg, Tennessee", "short": "Gatlinburg", "title_name": "Smoky Mountains",
        "region": "the Smoky Mountains", "where": "Gatlinburg, Tennessee, in the Smoky Mountains",
        "status": "open",
        "img": ("../assets/img/gatlinburg/house-dusk-portrait-834.webp",
                "../assets/img/gatlinburg/house-dusk-portrait-600.webp 600w, ../assets/img/gatlinburg/house-dusk-portrait-834.webp 834w",
                834, 1112, "The private house in Gatlinburg lit up at dusk against the Smoky Mountains"),
        "copy": "Five days in a private house at the edge of the Smoky Mountains. Strength sessions with Kayla Freeman every morning, a mountain hike, a wellness day, and every meal at the house.",
        "prices": [("Shared room", [(None, 1600)]), ("Private king suite", [(None, 2900)])],
        "note": "$500 holds your room. Fly into Knoxville; from the airport forward, the logistics are ours.",
        "cta": ("/retreats/gatlinburg/#rooms", "Choose your room", "retreats-card-rooms"),
        "more": "See the week", "close_label": "Choose your Gatlinburg room", "close_cta": "retreats-close-rooms",
        "includes": "Gatlinburg adds morning strength sessions with Kayla, workshops, a hike and a wellness day.",
        "explore": "a Smoky Mountain hike", "lead": "Kayla Freeman in Gatlinburg",
    },
    {
        "name": "Wild Canvas: The Arizona Edition", "url": "/retreats/arizona/",
        "start": D(2027, 5, 5), "end": D(2027, 5, 9), "when": "5&ndash;9 May 2027",
        "place": "Peoria, Arizona", "short": "Arizona", "title_name": "Arizona",
        "region": "the Arizona desert", "where": "Peoria, Arizona, at the edge of the Sonoran desert",
        "status": "open",
        "img": ("../assets/img/arizona/table-set-portrait-848.webp",
                "../assets/img/arizona/table-set-portrait-600.webp 600w, ../assets/img/arizona/table-set-portrait-848.webp 848w",
                848, 1130, "A long table set for dinner under a covered patio at dusk, small bonsai trees down the middle."),
        "copy": "Five days in a painted house on the edge of the Sonoran desert, with guided creative sessions led by abstract artist Dr. Clarissa Castillo-Ramsey. Lodging, every meal and the airport shuttles are included. No art experience needed.",
        "prices": [("Shared room", [(D(2026, 12, 31), 1675), (None, 1800)])],
        "note": "$500 holds your room.",
        "cta": ("/retreats/arizona/#rooms", "Hold your room", "retreats-card-arizona"),
        "more": "See the week", "close_label": "Hold your Arizona room", "close_cta": "retreats-close-arizona",
        "includes": "Arizona adds guided creative sessions with Clarissa, every art supply and the airport shuttles from Phoenix.",
        "explore": "the Sonoran desert", "lead": "artist Dr. Clarissa Castillo-Ramsey in Arizona",
    },
    {
        "name": "Rise Into Her: The Greece Edition", "url": "/retreats/greece/",
        "start": D(2027, 8, 13), "end": D(2027, 8, 20), "when": "13&ndash;20 August 2027",
        "place": "Douliana, Crete", "short": "Greece", "title_name": "Crete",
        "region": "the hills of Crete", "where": "Douliana, Crete",
        "status": "full",
        "img": ("../assets/img/greece/dinner-1200.webp",
                "../assets/img/greece/dinner-600.webp 600w, ../assets/img/greece/dinner-900.webp 900w, ../assets/img/greece/dinner-1200.webp 1200w",
                1200, 1200, "An outdoor dining table under a lantern-lit pergola at dusk at Armonia Retreat Center in Crete"),
        "copy": "Eight days at Armonia Retreat Center in a Cretan hillside village, fifteen minutes from the sea. Movement with Kris Krause, gorge trails from the front door, and food cooked on site.",
        "prices": [(None, [(None, 3450)])],
        "note": "Every seat is spoken for. The list is how they get filled when one opens.",
        "cta": (GREECE_WAIT, "Join the waitlist", "retreats-card-greece-wait"),
        "more": "Everything about Greece",
        "includes": "Crete adds daily movement with Kris, every group excursion and ground transport from Chania.",
        "explore": "the Cretan sea", "lead": "Kris Krause in Crete",
    },
]

# ---------------------------------------------------------------------------
# Everything below is built from HERO and RETREATS.
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}


def and_join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def money(n):
    return "${:,}".format(n)


def rate(tiers):
    """The amount in force today: the first tier whose last day is today or later."""
    for until, amount in tiers:
        if until is None or TODAY <= until:
            return amount
    return tiers[-1][1]


def rate_words(tiers, label=""):
    """'$1,675 for a shared room through 31 December 2026, then $1,800' while an early rate runs."""
    live = [(u, a) for u, a in tiers if u is None or TODAY <= u]
    out = money(live[0][1]) + label
    if live[0][0] is not None and len(live) > 1:
        u = live[0][0]
        out += " through %d %s %d, then %s" % (u.day, MONTHS[u.month - 1], u.year, money(live[1][1]))
    return out


UPCOMING = [r for r in RETREATS if r["end"] >= TODAY]
assert UPCOMING, "Every retreat in RETREATS has ended: add the next ones before building."
OPEN = [r for r in UPCOMING if r["status"] == "open"]
NEXT = OPEN[0] if OPEN else None
_years = sorted({r["start"].year for r in UPCOMING})
YEAR = str(_years[0]) if len(_years) == 1 else "%d&ndash;%d" % (_years[0], _years[-1])
YEAR_TXT = YEAR.replace("&ndash;", "-")
REGIONS = and_join(r["region"] for r in UPCOMING)

PILL = {"open": '<span class="hv-pill rx-pill">Booking open</span>',
        "full": '<span class="hv-pill rx-pill rx-pill--ink">Full &middot; Waitlist open</span>'}


def card(r):
    src, srcset, w, h, alt = r["img"]
    note = r["note"]
    for label, tiers in r["prices"]:
        live = [(u, a) for u, a in tiers if u is None or TODAY <= u]
        if live[0][0] is not None and len(live) > 1:
            u = live[0][0]
            note = "Early rate through %d %s, %s from %d %s. %s" % (
                u.day, MONTHS[u.month - 1], money(live[1][1]),
                (u + datetime.timedelta(days=1)).day, MONTHS[(u + datetime.timedelta(days=1)).month - 1], note)
    dl = ""
    shown = [(lab, t) for lab, t in r["prices"] if lab]
    if shown and r["status"] == "open":
        dl = "\n          <dl>%s</dl>" % "".join(
            "<div><dt>%s</dt><dd>%s</dd></div>" % (lab, money(rate(t))) for lab, t in shown)
    href, label, cta = r["cta"]
    arrow = " " + ARW if r["status"] == "open" else ""
    return """      <li class="rx-date">
        <figure><img src="%s" srcset="%s" sizes="(min-width: 60rem) 24rem, 92vw" width="%d" height="%d" alt="%s" loading="lazy"></figure>
        <div class="rx-date-body">
          %s
          <p class="rx-when">%s &middot; %s</p>
          <h3>%s</h3>
          <p>%s</p>%s
          <p class="rx-note">%s</p>
          <div class="hv-btns"><a class="hv-btn hv-btn--ink" href="%s" data-cta="%s">%s%s</a><a class="hv-link" href="%s">%s</a></div>
        </div>
      </li>""" % (src, srcset, w, h, alt, PILL[r["status"]], r["when"], r["place"], r["name"],
                  r["copy"], dl, note, href, cta, label, arrow, r["url"], r["more"])


def where_answer():
    parts = []
    for r in UPCOMING:
        s = "%s, %s" % (r["where"], r["when"])
        if r["status"] == "full":
            s += ", which is full with a waitlist open"
        parts.append(s + ".")
    return " ".join(parts) + " Private retreats for your own group run by inquiry."


def cost_answer():
    parts = []
    for r in UPCOMING:
        bits = []
        for label, tiers in r["prices"]:
            bits.append(rate_words(tiers, (" for %s" % ("the " + label.lower() if "suite" in label.lower() else "a " + label.lower())) if label else ""))
        parts.append("%s is %s." % (r["short"], and_join(bits)))
    each = " at each" if len(UPCOMING) > 1 else ""
    return " ".join(parts) + " $500 holds your place%s. Every figure is published on the retreat&rsquo;s own page." % each


def next_block():
    if not NEXT:
        return ""
    low = min(rate(t) for _, t in NEXT["prices"])
    return ('<div class="rx-next"><span>Next retreat</span><p><b>%s &middot; %s</b>From %s, and $500 holds your room.</p></div>'
            % (NEXT["place"], NEXT["when"], money(low)))


def close_buttons():
    out = []
    for i, r in enumerate(OPEN[:2]):
        out.append('<a class="hv-btn %s" href="%s" data-cta="%s">%s%s</a>' % (
            "hv-btn--ink" if i == 0 else "hv-btn--line", r["cta"][0], r["close_cta"], r["close_label"],
            " " + ARW if i == 0 else ""))
    if not out:
        out.append('<a class="hv-btn hv-btn--ink" href="#dates">See the retreats %s</a>' % ARW)
    return "\n      ".join(out)


def close_lede():
    if not OPEN:
        return "Every seat is spoken for. The waitlist is how they get filled when one opens."
    say = and_join("%s in %s" % (r["short"], MONTHS[r["start"].month - 1]) for r in OPEN)
    return "%s %s booking now. $500 holds your room." % (say, "is" if len(OPEN) == 1 else "are")


def proof_cta():
    if not NEXT:
        return ""
    return ('<div class="rx-proof-cta"><a class="hv-btn hv-btn--ink" href="%s" data-cta="retreats-proof-rooms">%s %s</a><span>$500 holds your room</span></div>'
            % (NEXT["cta"][0], NEXT["close_label"], ARW))


FAQ = [
    ("Where are the %s women's retreats?" % YEAR_TXT, where_answer()),
    ("Can I come on my own?",
     "Yes, and most women do. Coming solo is the normal way to do this, not the brave version of it. The groups are small enough that by the second day you are not on the edge of anything."),
    ("How active are the retreats?",
     "Movement is led every morning and shaped around who is in the room, not around who is fittest. Each week gets outside, and you can always sit an outing out. If stairs and trails are a real concern, tell me before you book and I will be straight with you."),
    ("Are the retreats all-inclusive?",
     "Everything on the ground is: your room and every meal at each one. " + " ".join(r["includes"] for r in UPCOMING)
     + " Airfare and travel insurance are not included anywhere."),
    ("What does it cost and how do I hold a seat?", cost_answer()),
    ("Can you accommodate how I eat?",
     "Yes. List anything when you book and it reaches the kitchen well before you land."),
    ("Do I need travel insurance?",
     "It is not required, and I would buy it the day you book. The deposit is non-refundable and your flight will be booked months out."),
    ("Are the retreats women only?",
     "Yes. Each retreat says so on its own page."),
]

S = lambda quote, who, where: (
    '<figure class="hv-slide" data-slide><blockquote><p>&ldquo;%s&rdquo;</p></blockquote>'
    '<figcaption>%s &middot; %s</figcaption></figure>' % (quote, who, where))

R = "../assets/img/retreats/"
FIG = lambda stem, alt: (
    '<figure><img src="%s%s-1000.webp" srcset="%s%s-600.webp 600w, %s%s-1000.webp 1000w" '
    'sizes="(min-width: 60rem) 16rem, 92vw" width="1000" height="1250" alt="%s" loading="lazy"></figure>'
    % (R, stem, R, stem, R, stem, alt))

MAIN = """<main id="main">

<section class="ww-hero rx-hero" aria-labelledby="rx-h">
  <div class="hv-wrap ww-hero-grid">
    <div class="ww-hero-copy">
      <h1 class="hv-label" id="rx-h">Women&rsquo;s wellness retreats &middot; %(YEAR)s</h1>
      <p class="ww-display">%(DISPLAY)s</p>
      <p class="hv-lede">Small retreats for women in %(REGIONS)s. Move every morning, get out into a place you have never been, eat at a table somebody else set, and sleep like you mean it. The house, every meal and every plan are handled.</p>
      <div class="hv-btns">
        <a class="hv-btn hv-btn--ink" href="#dates" data-cta="retreats-hero-dates">See the %(YEAR)s retreats %(ARW)s</a>
        <a class="hv-btn hv-btn--line" href="#week">What the week holds</a>
      </div>
      %(NEXT)s
    </div>
    <figure class="ww-arch">
      <img src="../assets/img/retreats/%(HIMG)s-1000.webp" srcset="../assets/img/retreats/%(HIMG)s-600.webp 600w, ../assets/img/retreats/%(HIMG)s-1000.webp 1000w" sizes="(min-width: 64rem) 30rem, 90vw" width="%(HW)d" height="%(HH)d" alt="%(HALT)s" fetchpriority="high">
      <figcaption><span>%(HWHERE)s</span><b>%(HLINE)s</b></figcaption>
    </figure>
  </div>
</section>

<!-- PROOF, straight under the hero. -->
<section class="hv-proof rx-proofstrip" aria-label="What guests said">
  <div class="hv-wrap rx-proofstrip-in">
    <span class="hv-label">Costa Rica &middot; April 2026</span>
    <blockquote>&ldquo;The fact that you&rsquo;re even considering it should tell you that you should go.&rdquo;<cite>Kristi, retreat guest</cite></blockquote>
    <blockquote>&ldquo;I learned that I matter too.&rdquo;<cite>Melissa, retreat guest</cite></blockquote>
  </div>
</section>

<!-- THE DATES, built from RETREATS at the top of this file. -->
<section class="hv-sec" id="dates" aria-labelledby="rx-dates">
  <div class="hv-wrap">
    <div class="ww-head">
      <span class="hv-label">%(YEAR)s women&rsquo;s retreats</span>
      <h2 class="hv-h2" id="rx-dates">%(COUNT)s</h2>
    </div>
    <ul class="rx-dates" role="list">
%(CARDS)s
    </ul>
  </div>
</section>

<!-- THE WEEK, December 2026: what five days hold, in four parts, each with
     a real frame from Costa Rica. Replaces "For the woman everyone depends
     on", which sold relief from burden rather than the week itself. -->
<section class="hv-sec ww-path rx-week" id="week" aria-labelledby="rx-week">
  <div class="hv-wrap">
    <div class="ww-head">
      <span class="hv-label">What the week holds</span>
      <h2 class="hv-h2" id="rx-week">Stronger, rested, <em>and out in the world.</em></h2>
      <p class="hv-lede">Every retreat is built from the same four things. The place changes; the shape of the days does not.</p>
    </div>
    <ol class="rx-week-list" role="list">
      <li>%(F1)s<h3>Move</h3><p>Every morning, led by a coach who works with the room in front of her: strength, stretching, water, trails. You go home stronger, not sore.</p></li>
      <li>%(F2)s<h3>Explore</h3><p>Each week gets out into its place. In Costa Rica that meant a zip line over the forest and kayaks through the mangroves. In %(YEAR)s it is %(EXPLORE)s.</p></li>
      <li>%(F3)s<h3>Eat</h3><p>Every meal is made for you and eaten at one long table. Tell me how you eat when you book, and the kitchen has it before you land.</p></li>
      <li>%(F4)s<h3>Rest</h3><p>Open afternoons, early nights, and a sunset with nowhere to be after it. Nobody hands you a workbook. You leave with more energy than you came with.</p></li>
    </ol>
%(WEEK_MORE)s  </div>
</section>

<!-- COSTA RICA: the proof. Melissa's video and the guests' words, moved
     here from About. -->
<section class="hv-sec" aria-labelledby="rx-cr">
  <div class="hv-wrap">
    <div class="ww-head">
      <span class="hv-label">Costa Rica &middot; April 2026</span>
      <h2 class="hv-h2" id="rx-cr">How it felt, <em>in their words.</em></h2>
      <p class="hv-lede">Rise &amp; Reground ran in Nosara, Costa Rica, in April 2026. This is what the women said afterward.</p>
    </div>
    <div class="rx-proof">
      <figure class="au-vid rx-vid">
        <a class="rt-play melissa-play" data-video="DrrP4hdw0lo" data-src="../assets/video/melissa.mp4" data-start="3" data-title="Melissa on the Costa Rica retreat" href="../assets/video/melissa.mp4#t=3">
          <img src="../assets/img/retreats/melissa-poster-405.webp" srcset="../assets/img/retreats/melissa-poster-300.webp 300w, ../assets/img/retreats/melissa-poster-405.webp 405w" sizes="(min-width: 60rem) 20rem, 74vw" width="405" height="720" loading="lazy" decoding="async" alt="Melissa, speaking to her phone camera in her car on the way home from the retreat.">
          <span class="au-play" aria-hidden="true"><svg width="18" height="20" viewBox="0 0 18 20" fill="currentColor"><path d="M0 0l18 10L0 20z"/></svg></span>
          <span class="hv-vh">Play Melissa&rsquo;s video about the Costa Rica retreat</span></a>
        <figcaption><b>&ldquo;I learned that I matter too.&rdquo;</b> Melissa recorded this on her phone on the drive home. Three minutes, not edited.</figcaption>
      </figure>
      <div class="hv-slides" data-slides aria-roledescription="carousel" aria-label="What guests said">
        <div class="hv-slides-track" aria-live="off">
          %(S1)s
          %(S2)s
          %(S3)s
          %(S4)s
          %(S5)s
          %(S6)s
        </div>
        <div class="hv-slides-nav" hidden>
          <button type="button" class="hv-slides-prev" aria-label="Previous review"><svg viewBox="0 0 16 10" fill="none" aria-hidden="true"><path d="M5 1L1 5l4 4M1 5h15" stroke="currentColor" stroke-width="1.2"/></svg></button>
          <div class="hv-slides-dots" role="group" aria-label="Choose a review"></div>
          <button type="button" class="hv-slides-next" aria-label="Next review"><svg viewBox="0 0 16 10" fill="none" aria-hidden="true"><path d="M11 1l4 4-4 4M15 5H0" stroke="currentColor" stroke-width="1.2"/></svg></button>
        </div>
      </div>
    </div>
    %(PROOF_CTA)s
  </div>
</section>

<!-- THE HOST: her face on the hub. Bio adapted from the Arizona host card. -->
<section class="hv-sec rx-format rx-host" id="host" aria-labelledby="rx-host">
  <div class="hv-wrap au-row">
    <figure class="au-photo"><img src="../assets/img/retreats/cydnie-greece-1000.webp" srcset="../assets/img/retreats/cydnie-greece-600.webp 600w, ../assets/img/retreats/cydnie-greece-1000.webp 1000w" sizes="(min-width: 60rem) 24rem, 80vw" width="1000" height="1407" alt="Cydnie Jocelyn standing in a white shirt, smiling" loading="lazy"></figure>
    <div>
      <span class="hv-label">Your host</span>
      <h2 class="hv-h2" id="rx-host">I&rsquo;m Cydnie, and I am <em>in the house all week.</em></h2>
      <p class="rx-format-copy">I went on a retreat before I ever ran one, and came home clear-headed for the first time in a long stretch. I&rsquo;m a wife and a mom, and I know how fast a woman ends up last on her own list. So I build weeks where you are first on it: moving in the morning, out exploring by afternoon, at a full table by night.</p>
      <p class="rx-format-copy">I plan every detail and I bring in the best people I know to lead with me: %(LEADS)s.</p>
      <p class="au-why">Come as you are. <em>Go home more yourself.</em></p>
    </div>
  </div>
</section>

<!-- PRIVATE RETREATS -->
<section class="hv-sec ww-standards rx-private" aria-labelledby="rx-private">
  <div class="hv-wrap au-row">
    <div>
      <span class="hv-label">By inquiry</span>
      <h2 class="hv-h2" id="rx-private">Bring your <em>own group.</em></h2>
    </div>
    <div>
      <p class="sd-truth-copy">Already have your people? I will build the week around them: your group, your dates, your place. Friends, teams and communities all book this way. The price depends on where and how long, so it starts with a conversation.</p>
      <div class="hv-btns" style="margin-top:2rem"><a class="hv-btn hv-btn--blue rx-btn-light" href="%(PRIVATE)s" data-cta="retreats-private">Start a private inquiry %(ARW)s</a></div>
    </div>
  </div>
</section>

<section class="hv-sec" id="faq" aria-labelledby="faq-h">
  <div class="hv-wrap hv-faq ww-faq">
    <div>
      <span class="hv-label">Before you book</span>
      <h2 class="hv-h2" id="faq-h">What people <em>ask.</em></h2>
      <p class="hv-lede">Something not here? <a class="hv-inline" href="/contact/">Ask me directly.</a></p>
    </div>
    <div class="hv-faq-list">
%(FAQ)s
    </div>
  </div>
</section>

<section class="hv-close" aria-labelledby="close-h">
  <div class="hv-wrap">
    <span class="hv-label hv-label--c">%(YEAR)s</span>
    <h2 class="hv-h2" id="close-h">Give yourself <em>the week.</em></h2>
    <p class="hv-lede">%(CLOSE_LEDE)s</p>
    <div class="hv-btns">
      %(CLOSE_BTNS)s
    </div>
  </div>
</section>

</main>
""" % {
    "YEAR": YEAR, "DISPLAY": HERO["display"], "REGIONS": REGIONS, "NEXT": next_block(),
    "HIMG": HERO["img"], "HW": HERO["w"], "HH": HERO["h"], "HALT": HERO["alt"], "HWHERE": HERO["where"], "HLINE": HERO["line"],
    "COUNT": ("One place. <em>Make it yours.</em>" if len(UPCOMING) == 1 else
              "%s places. <em>Pick yours.</em>" % WORDS.get(len(UPCOMING), str(len(UPCOMING)))),
    "CARDS": "\n".join(card(r) for r in UPCOMING),
    "EXPLORE": and_join(r["explore"] for r in UPCOMING), "LEADS": and_join(r["lead"] for r in UPCOMING),
    "WEEK_MORE": ('    <p class="rx-week-more">Want the hour by hour? <a class="hv-inline" href="/retreats/gatlinburg/#days">See Gatlinburg, day by day.</a></p>\n'
                  if any(r["url"] == "/retreats/gatlinburg/" for r in UPCOMING) else ""),
    "PROOF_CTA": proof_cta(), "CLOSE_LEDE": close_lede(), "CLOSE_BTNS": close_buttons(),
    "F1": FIG("cr-move", "Women in a pool in Costa Rica with their arms in the air, following a water workout"),
    "F2": FIG("cr-zip", "A retreat guest clipped onto a zip line above the dry forest in Costa Rica, a guide beside her"),
    "F3": FIG("cr-table", "Women at a long white table under an open wooden roof, mid lunch"),
    "F4": FIG("cr-sand", "A woman sitting on a towel on the sand, watching the sun go down over the Pacific"),
    "ARW": ARW, "PRIVATE": PRIVATE, "FAQ": L.faq_html(FAQ),
    "S1": S('I was burnt out and struggling to figure out why I always felt behind. My need to be perfect and always reliable had become the reason I failed to show up for myself when I needed it the most.', 'Kristi', 'Rise &amp; Reground, Costa Rica'),
    "S2": S('Intimate group size, and leaders able to make us think, laugh and cry without judgement. No waiting, no rushing.', 'Carol', 'Rise &amp; Reground, Costa Rica'),
    "S3": S('I walked in carrying fear that the experience would take more from me than I had to give. I left being able to breathe, with old and new friends who cared about me.', 'BJB', 'Rise &amp; Reground, Costa Rica'),
    "S4": S('It greatly surpassed all my expectations. My only regret was that I did not pack more swim suits.', 'Alice', 'Rise &amp; Reground, Costa Rica'),
    "S5": S('If you are weary from life and want to reset and refresh yourself, take a chance on an experience that will not disappoint you if you attend with open hands and heart.', 'Carol', 'Rise &amp; Reground, Costa Rica'),
    "S6": S('The friends you meet will be there for you if you are willing to reach out and share yourself. Costa Rica will remain in my heart forever.', 'BJB', 'Rise &amp; Reground, Costa Rica'),
}

graph = L.old_graph("retreats/index.html")
TITLE = "Women's Retreats %s | %s" % (YEAR_TXT, and_join(r["title_name"] for r in UPCOMING).replace(" and ", " & "))
if len(TITLE) > 60:
    TITLE = "Women's Retreats %s | Cydnie Jocelyn" % YEAR_TXT
DESC = ("Small women's wellness retreats in %s: %s. Morning movement, time outdoors, every meal made for you."
        % (YEAR_TXT, and_join("%s in %s" % (r["title_name"], MONTHS[r["start"].month - 1]) for r in UPCOMING)))
assert len(DESC) <= 160, (len(DESC), DESC)
for n in graph:
    if n.get("@type") == "WebPage":
        n["name"] = "Women's Retreats %s" % YEAR_TXT
        n["description"] = DESC
        n["primaryImageOfPage"] = L.SITE + "/assets/og/retreats.jpg"
        n["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": L.SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Retreats", "item": URL}]}
    if n.get("@type") == "ItemList":
        n["name"] = "%s retreat dates" % YEAR_TXT
        n["numberOfItems"] = len(UPCOMING)
        # Each points at the Event that the retreat's own page carries.
        n["itemListElement"] = [{"@type": "ListItem", "position": i + 1, "name": r["name"],
                                 "url": L.SITE + r["url"], "item": {"@id": L.SITE + r["url"] + "#event"}}
                                for i, r in enumerate(UPCOMING)]
    if n.get("@type") == "FAQPage":
        n.update(L.faq_node(URL, [(q, re.sub(r"<[^>]+>", "", a)) for q, a in FAQ]))

PRELOAD = ('<link rel="preload" as="image" href="../assets/img/retreats/%(i)s-1000.webp" '
           'imagesrcset="../assets/img/retreats/%(i)s-600.webp 600w, ../assets/img/retreats/%(i)s-1000.webp 1000w" '
           'imagesizes="(min-width: 64rem) 30rem, 90vw" type="image/webp" fetchpriority="high">\n' % {"i": HERO["img"]})

# The retreat guides (tools/gen_retreat_places.py), just above the FAQ.
from gen_retreat_places import guides_html
_FAQ = '<section class="hv-sec" id="faq" aria-labelledby="faq-h">'
assert MAIN.count(_FAQ) == 1
MAIN = MAIN.replace(_FAQ, guides_html(exclude=None) + "\n" + _FAQ, 1)

n = L.render(
    out="retreats/index.html", depth=1, active="/retreats/",
    title=TITLE, description=DESC,
    canonical=URL,
    og_title="Women's Retreats %s | Cydnie Jocelyn" % YEAR_TXT,
    og_description="%s Women's retreats in %s, %s." % (re.sub(r"<[^>]+>", "", HERO["display"]), REGIONS, YEAR_TXT),
    og_image="retreats.jpg",
    graph=graph, main=MAIN, preload=PRELOAD, body_class="ww-page",
    reveal=(".ww-head", ".rx-date", ".au-row > div", ".hv-slides", ".rx-proof-cta", ".rx-week-list > li"),
    reveal_imgs=(".rx-vid", ".rx-host .au-photo"),
)
print("written", n)
