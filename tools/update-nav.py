#!/usr/bin/env python3
"""Write the shared site navigation into every public page.

The menu is defined once in MENU below. Each page keeps its own call-to-action
button (stored between the SITE NAV CTA markers), so run this after changing the
menu and every page updates the same way:

    python3 tools/update-nav.py

A page that does not have the markers yet gets them the first time, replacing
its old <nav>, header bar or logo strip.
"""
import datetime, html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CALL = "https://tidycal.com/quinitaw/discovery-call"

# (label, href, short description[, ends]). A label starting with "#" is a group heading.
# "ends" (ISO date-time) hides a limited-time item: js/site-nav.js removes it in the browser after
# that moment, and this script leaves it out entirely once the date has passed.
MENU = [
    ("Consulting", "/index.html#consulting", True, [
        ("#Audits", None, None),
        ("Systems Audit", "/systems-workflow-review.html", "Find where your systems leak time and money"),
        ("Systems Mini Audit", "https://tidycal.com/quinitaw/systems-discovery", "One workflow, one hour, $250", "2026-12-31T23:59:59-08:00"),
        ("Fractional COO", "/systems-workflow-review.html#price", "Ongoing operations leadership"),
        ("#Services", None, None),
        ("Data Strategy &amp; Power BI", "/data-strategy-consulting.html", "Dashboards and reporting you can trust"),
        ("Systems Integration", "/systems-integration-consulting.html", "Make your tools talk to each other"),
        ("AI Readiness Consulting", "/ai-readiness-consulting.html", "Get your data and team ready for AI"),
        ("Startup &amp; SMB Data Strategy", "/startup-smb-data-strategy.html", "Right-sized data for growing teams"),
        ("#Nonprofits", None, None),
        ("Nonprofit Consulting", "/nonprofit-consulting.html", "Systems and data for mission-driven teams"),
        ("Nonprofit Data Systems &amp; AI", "/nonprofit-data-systems-consulting.html", "CRM, reporting and AI readiness"),
        ("Tech Support Retainers", "/nonprofit-technical-support.html", "Ongoing help when you need it"),
    ]),
    ("Training", "/index.html#training", False, [
        ("Nonprofit AI Training", "/nonprofit-ai-training/cohort-offer.html", "Grant Proposal Agent cohort"),
        ("AI for Nonprofits Workshop", "/nonprofit-ai-training/workshop-landing.html", "Free live workshop"),
        ("Power BI Training", "/data-strategy-consulting.html", "Dashboards your team can run themselves"),
        ("In-Person Lead Funnel Webinar", "/running-lean-webinar.html", "Free recording: You Spoke. They Clapped."),
        ("Custom Team Training", CALL, "Data literacy and AI for your team"),
        ("Lunch &amp; Learn Resources", "/lunch-and-learn.html", "Slides and links from past sessions"),
    ]),
    ("Resources", "/index.html#resources", False, [
        ("Free Guide: 5 Fixes for AI", "/ai-ready-kit.html", "Make AI actually know your business"),
        ("Skill Gap Finder", "/skill-gap-finder.html", "Find the Claude skills that fit your work"),
        ("Systems Gap Checklist", "/systems-gap-checklist.html", "Spot where your systems fall short"),
        ("Which Claude Skills Fit You?", "/claude-small-business-skills.html", "Guide to Claude for small business"),
        ("Claude + Your Tech Stack", "/claude-tech-stack-guide.html", "What connects to what"),
        ("AI Search Cheatsheet", "/google-ai-search.html", "Get found by AI search"),
        ("AI Clarity for Nonprofits", "https://www.skool.com/ai-clarity-for-nonprofits-1475", "Free community"),
    ]),
]
LINKS = [("Systems Audit", "/systems-workflow-review.html"), ("About", "/about.html")]

DEFAULT_CTA = f'<a href="{CALL}" class="sn-cta" target="_blank" rel="noopener">Free Discovery Call →<span class="sn-ext"> (opens in a new tab)</span></a>'

# Public pages that get the nav. Value: options.
#   static=True  -> nav does not stick (page has its own sticky tool bar)
#   cta=...      -> CTA to use when the page has no old nav CTA to carry over
PAGES = {
    "index.html": {}, "about.html": {}, "privacy.html": {},
    "systems-workflow-review.html": {}, "ai-readiness-consulting.html": {}, "data-strategy-consulting.html": {},
    "nonprofit-consulting.html": {}, "nonprofit-data-systems-consulting.html": {}, "nonprofit-technical-support.html": {},
    "seattle-eastside-it-data-consulting.html": {}, "startup-smb-data-strategy.html": {},
    "systems-integration-consulting.html": {}, "running-lean-webinar.html": {}, "webinar-thank-you.html": {},
    "google-ai-search.html": {}, "lunch-and-learn.html": {},
    "nonprofit-ai-training/cohort-offer.html": {}, "nonprofit-ai-training/workshop-landing.html": {},
    "claude-small-business-skills.html": {"cta": '<a class="sn-cta" href="/skill-gap-finder.html">Find my skills →</a>'},
    "claude-tech-stack-guide.html": {"cta": '<button class="sn-cta print-btn" type="button" onclick="window.print()">Save as PDF</button>'},
    "skill-gap-finder.html": {"static": True},
    "systems-gap-checklist.html": {"static": True},
    "ai-ready-kit.html": {"cta": '<a class="sn-cta" href="#optin-form">Get the Free Guide →</a>'},
    "np-ai-ready-kit.html": {"cta": '<a class="sn-cta" href="#optin-form">Get the Free Guide →</a>'},
    "5-ai-fixes-thank-you.html": {},
}

START, END = "<!-- SITE NAV: written by tools/update-nav.py; edit the menu there -->", "<!-- /SITE NAV -->"
CTA_START, CTA_END = "<!-- SITE NAV CTA -->", "<!-- /SITE NAV CTA -->"
FONT_LINK = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500&display=swap">'


def is_ext(href):
    return href.startswith("http")


def same(href, page):
    path = href.split("#")[0]
    return "#" not in href and path.lstrip("/") == page


def expired(entry):
    if len(entry) < 4:
        return False
    return datetime.datetime.now(datetime.timezone.utc) > datetime.datetime.fromisoformat(entry[3])


def li(entry, page, indent):
    label, href, desc = entry[:3]
    ends = f' data-ends="{entry[3]}"' if len(entry) > 3 else ""
    return f"{indent}<li{ends}>{link(label, href, desc, page)}</li>"


def link(label, href, desc, page):
    attrs = f'href="{href}"'
    if is_ext(href):
        attrs += ' target="_blank" rel="noopener"'
    if same(href, page):
        attrs += ' aria-current="page"'
    small = f"<small>{desc}</small>" if desc else ""
    ext = '<span class="sn-ext"> (opens in a new tab)</span>' if is_ext(href) else ""
    return f"<a {attrs}>{label}{ext}{small}</a>"


def build(page, cta, static):
    out = [START, f'<nav class="site-nav{" sn-static" if static else ""}" aria-label="Main">', '  <div class="sn-bar">',
           '    <a class="sn-logo" href="/index.html" aria-label="QAMW Consulting home">QAMW<span>.</span></a>',
           '    <ul class="sn-menu" id="sn-menu">']
    for i, (label, all_href, wide, entries) in enumerate(MENU):
        pid = f"sn-panel-{label.lower()}"
        entries = [e for e in entries if not expired(e)]
        current = any(e[1] and same(e[1], page) for e in entries)
        cls = "sn-top is-current" if current else "sn-top"
        out.append(f'      <li class="sn-item has-panel{" has-wide" if wide else ""}">')
        out.append(f'        <button type="button" class="{cls}" aria-expanded="false" aria-controls="{pid}">{label}<span class="sn-caret" aria-hidden="true"></span></button>')
        out.append(f'        <ul class="sn-panel{" sn-wide" if wide else ""}" id="{pid}">')
        if wide:
            groups, cur = [], None
            for e in entries:
                if e[0].startswith("#"):
                    cur = [e[0][1:], []]; groups.append(cur)
                else:
                    cur[1].append(e)
            for name, links in groups:
                gid = f"{pid}-{name.lower()}"
                out.append(f'          <li><span class="sn-group-label" id="{gid}">{name}</span><ul aria-labelledby="{gid}">')
                for e in links:
                    out.append(li(e, page, "            "))
                out.append("          </ul></li>")
        else:
            for e in entries:
                out.append(li(e, page, "          "))
        out.append(f'          <li class="sn-all"><a href="{all_href}">All {label.lower()} →</a></li>')
        out.append("        </ul>")
        out.append("      </li>")
    for l, h in LINKS:
        cur = ' aria-current="page"' if same(h, page) else ""
        out.append(f'      <li class="sn-item"><a class="sn-top" href="{h}"{cur}>{l}</a></li>')
    out += ["    </ul>", f"    {CTA_START}{cta}{CTA_END}",
            '    <button type="button" class="sn-toggle" aria-expanded="false" aria-controls="sn-menu"><span class="sn-bars" aria-hidden="true"></span><span class="sn-toggle-text">Menu</span></button>',
            "  </div>", "</nav>", END]
    return "\n".join(out)


def convert_cta(tag):
    """Turn an old .nav-cta link into a .sn-cta link, announcing new tabs."""
    tag = re.sub(r'class="([^"]*)\bnav-cta\b([^"]*)"', lambda m: f'class="{(m.group(1) + "sn-cta" + m.group(2)).strip()}"', tag)
    if 'target="_blank"' in tag:
        if "rel=" not in tag:
            tag = tag.replace('target="_blank"', 'target="_blank" rel="noopener"')
        if "sn-ext" not in tag:
            tag = tag.replace("</a>", '<span class="sn-ext"> (opens in a new tab)</span></a>')
    return tag


OLD_NAV_PATTERNS = [
    re.compile(r"(?:<!-- *(?:NAV|Nav) *-->\s*)?<nav\b(?![^>]*aria-label=\"Breadcrumb)[^>]*>.*?</nav>", re.S),
    re.compile(r'<div class="lp-nav">.*?</div>', re.S),
    re.compile(r'<header class="nav">.*?</header>', re.S),
]


def process(page, opts):
    path = os.path.join(ROOT, page)
    src = open(path, encoding="utf-8").read()
    s = src
    if START in s:
        cta = s.split(CTA_START, 1)[1].split(CTA_END, 1)[0]
        block = build(page, cta, opts.get("static"))
        s = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda m: block, s, count=1, flags=re.S)
    else:
        cta = opts.get("cta")
        # the old top bar: the earliest match that comes before the main content
        main_at = re.search(r'<main\b|id="main"|id="stage"', s)
        limit = main_at.start() if main_at else len(s)
        found = [m for m in (pat.search(s) for pat in OLD_NAV_PATTERNS) if m and m.start() < limit]
        old = min(found, key=lambda m: m.start()) if found else None
        if old and not cta:
            m = re.search(r'<a\b[^>]*class="[^"]*\bnav-cta\b[^"]*"[^>]*>.*?</a>', old.group(0), re.S)
            cta = convert_cta(m.group(0)) if m else None
        cta = cta or DEFAULT_CTA
        block = build(page, cta, opts.get("static"))
        if old:
            s = s[:old.start()] + block + s[old.end():]
        else:
            m = re.search(r'<a class="skip-link"[^>]*>.*?</a>\s*', s, re.S)
            if not m:
                sys.exit(f"{page}: no place to put the nav")
            s = s[:m.end()] + block + "\n\n" + s[m.end():]
    # stylesheet, script and fonts
    if "/css/site-nav.css" not in s:
        s = s.replace('<link rel="stylesheet" href="/css/a11y.css">', '<link rel="stylesheet" href="/css/a11y.css">\n<link rel="stylesheet" href="/css/site-nav.css">', 1)
        if "/css/site-nav.css" not in s:
            s = s.replace("</head>", '<link rel="stylesheet" href="/css/site-nav.css">\n</head>', 1)
    if "/js/site-nav.js" not in s:
        s = s.replace("</body>", '<script src="/js/site-nav.js" defer></script>\n</body>', 1)
    if not re.search(r"family=Bebas\+Neue[^\"]*DM\+Mono", s):
        s = s.replace('<link rel="stylesheet" href="/css/site-nav.css">', FONT_LINK + '\n<link rel="stylesheet" href="/css/site-nav.css">', 1)
    if s != src:
        open(path, "w", encoding="utf-8").write(s)
        print("updated", page)


if __name__ == "__main__":
    for page, opts in PAGES.items():
        process(page, opts)
