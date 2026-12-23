"""Original static vector assets. All graphic data is generated locally."""
from base64 import b64encode
from pathlib import Path
from functools import lru_cache


def uri(svg):
    return "data:image/svg+xml;base64," + b64encode(svg.encode()).decode()


def vector(view, body):
    return uri(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{body}</svg>')


def asset(name, url):
    return f'<span aria-hidden="true" class="art {name}" style="background-image:url({url})"></span>'


PATHS = {
    "lock": '<rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="4"/><path d="m3 6 9 7 9-7"/>',
    "scan": '<path d="M8 3H5Q3 3 3 5v3m13-5h3q2 0 2 2v3M3 16v3q0 2 2 2h3m8 0h3q2 0 2-2v-3M2 12h20M8 8h8M8 16h6"/>',
    "file": '<path d="m12 2 10 5-10 5L2 7zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
    "history": '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 3"/>',
}


def icon(key, size=20):
    body = f'<g fill="none" stroke="#e6c88e" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{PATHS[key]}</g>'
    return asset("symbol", vector("0 0 24 24", body))


SHIELD = vector("0 0 36 40", """
<defs><linearGradient id="s" x2=".4" y2="1"><stop stop-color="#fff1c7"/><stop offset="1" stop-color="#d5a861"/></linearGradient></defs>
<path d="M18 1 34 7v11q0 13-16 21Q2 31 2 18V7Z" fill="url(#s)"/>
<path d="M7 12l11 9 11-9M18 21v11" stroke="#19150f" stroke-linejoin="round" stroke-width="3" fill="none"/>""")
LOGO = f'<a href="#home" class="brand" aria-label="IntentGuard AI home">{asset("shield",SHIELD)}<span>IntentGuard <b>AI</b></span></a>'

ENVELOPE = vector("0 0 300 170", """
<defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2=".6"><stop stop-color="#b58a50"/>
<stop offset=".46" stop-color="#ffecb4"/><stop offset="1" stop-color="#ac804a"/></linearGradient></defs>
<g fill="none" stroke="url(#gold)" stroke-width="1.6" stroke-linejoin="round">
<g opacity=".28"><rect x="98" y="48" width="104" height="72" rx="11" transform="rotate(-14 150 84)"/></g>
<g opacity=".58"><rect x="98" y="48" width="104" height="72" rx="11" transform="rotate(-7 150 84)"/></g>
<rect x="98" y="48" width="104" height="72" rx="11" fill="#201e19"/>
<path d="m99 57 45 34q6 4 12 0l45-34M102 115l36-29m60 29-36-29"/>
<path d="M75 49V38q0-10 10-10h12m106 0h12q10 0 10 10v11m0 70v11q0 10-10 10h-12m-106 0H85q-10 0-10-10v-11" opacity=".55"/></g>""")
RADAR = f"""<div class="ready"><div class="scan-art">{asset('envelope',ENVELOPE)}<i></i></div>
<strong>Ready to scan</strong><p>Your result will show the risk level, the requested action, and the evidence.</p></div>"""

PATHS.update({
    "intent": '<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="1.3"/>',
    "link": '<path d="M9 15l6-6M6 12l-2 2a4.3 4.3 0 0 0 6 6l3-3M11 7l3-3a4.3 4.3 0 0 1 6 6l-2 2"/>',
    "pressure": '<path d="M1 12h4l4-8 6 16 4-8h4"/>',
    "sender": '<path d="M21 12a9 9 0 1 0-3 7M16 8v5a2.5 2.5 0 0 0 5 0v-1"/><circle cx="12" cy="12" r="4"/>',
    "report": '<path d="M5 2h9l5 5v15H5zM14 2v6h5M9 12h6m-6 4h4"/>',
})


@lru_cache(maxsize=1)
def landing():
    checks = (("intent", "Intent analysis"), ("link", "Link checks"), ("sender", "Sender details"),
              ("pressure", "Urgency cues"), ("report", "Scan reports"), ("lock", "Local processing"))
    items = "".join(f'<span>{icon(k)}{v}</span>' for k, v in checks)
    return f"""
    <section class="hero" id="home" aria-label="IntentGuard AI">
      <div class="silk" aria-hidden="true"></div>
      <div class="hero-copy">
        <div class="kicker"><i></i> Private email analysis</div>
        <h1>Spot phishing before<br>you hit reply.</h1>
        <p>Check what an email asks you to do and see which details could make it risky.</p>
        <div class="hero-actions">
          <a class="launch" href="#scanner">Scan an email <span aria-hidden="true">↘</span></a>
          <a class="launch" href="#compare">Compare emails</a>
        </div>
      </div>
      <a class="cue" href="#scanner"><span>Scroll down</span><i aria-hidden="true"></i><span>to the scanner</span></a>
      <div class="ticker"><div><div>{items}</div><div aria-hidden="true">{items}</div></div></div>
    </section>"""


@lru_cache(maxsize=1)
def poster():
    path = Path(__file__).with_name("silk.jpg")
    if not path.exists():
        return "none"
    return "url(data:image/jpeg;base64," + b64encode(path.read_bytes()).decode() + ")"


def backdrop(motion, index):
    reduced = motion == "Reduced"
    rule = "*,*::before,*::after{animation:none!important;transition:none!important}" if reduced else ""
    return f"""<style>
    :root{{--still:{int(reduced)};--poster:{poster()}}}
    .st-key-workspace{{animation-name:enter{index}}}
    @keyframes enter{index}{{from{{opacity:.6;translate:0 5px}}to{{opacity:1;translate:0 0}}}}
    {rule}
    </style>"""
