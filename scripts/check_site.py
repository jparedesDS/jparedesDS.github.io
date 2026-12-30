#!/usr/bin/env python3
"""Site verification harness for the hiring-portfolio rebuild.

Run from the repo root after a Hugo build:

    python scripts/check_site.py

Prints a PASS/FAIL line per route and a summary (`OK 28/28`), exiting 0
when everything passes and 1 otherwise. Each task of the plan adds its
assertions to main()/check_route(). Stdlib only, plus PyMuPDF (fitz,
already installed) for the Task 11 CV PDF checks.
"""

import json
import os
import re
import sys
import tomllib
from datetime import date
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

try:
    import fitz  # PyMuPDF: Task 11 CV text/page checks only.
except ImportError:  # pragma: no cover - reported as a check failure.
    fitz = None

ROOT = Path(__file__).resolve().parent.parent

# Blog articles: route -> expected og:title (bilingual articles render
# Spanish first, so it is the Spanish title). Posts dated after today are
# scheduled: Hugo leaves them out until the Sunday rebuild, so only posts
# already due are checked. CHECK_FUTURE_POSTS=1 checks them all against
# a `hugo --buildFuture` build.
BLOG_POSTS = {
    "/en/blog/2026/11/09/how-subany-video-works/":
        "Cómo funciona subany.site: subtítulos en directo en el navegador",
    "/en/blog/2026/11/23/welding-defects-detection/":
        "Detección de defectos de soldadura con YOLO11x",
    "/en/blog/2026/11/25/fluorescent-penetrant-inspection/":
        "Detección de indicaciones de penetrantes con YOLO11l",
    "/en/blog/2026/11/29/cs2-weapon-detection/":
        "Un mAP de 0,993 que demuestra menos de lo que parece: detección de armas de CS2 con YOLO12m",
    "/en/blog/2026/12/04/cleanyourphone-reversible-debloat/":
        "Quitar el bloatware de Android sin root, con la seguridad suficiente para dejárselo a un agente",
    "/en/blog/2026/12/06/madrid-traffic-accidents/":
        "Predecir la gravedad de los accidentes de tráfico en Madrid con datos abiertos",
    "/en/blog/2026/12/13/dxf-round-trip/":
        "Convertir planos CAD en datos: extracción de entidades DXF con Python",
    "/en/blog/2026/12/20/hltv-performance-score/":
        "Un solo número para un jugador de CS2: un score de rendimiento con estadísticas de HLTV",
    "/en/blog/2026/12/27/lol-minimap-tracking/":
        "Seguimiento de campeones de League of Legends en el minimapa con YOLO11m",
    "/en/blog/2026/12/30/propovcs2-lab/":
        "PROPOVCS2 LAB: un mapa de puntería para CS2, sobre los hitbox reales",
    "/en/blog/2026/12/30/he-tennis/":
        "he_tennis en CS2: un clásico de Counter-Strike 1.6, reconstruido a partir de su .bsp",
    "/en/blog/2026/12/30/he-tennis-cs2/":
        "he_tennis_cs2: el clásico de 1.6, en una azotea al atardecer",
    "/en/blog/2026/12/30/scoutzknivez-gravity-v2/":
        "scoutzknivez_gravity_v2 en CS2: los saltos, los tiros y la luz de 1.6",
}


def _post_is_due(route):
    if os.environ.get("CHECK_FUTURE_POSTS") == "1":
        return True
    y, m, d = map(int, re.search(r"/(\d{4})/(\d{2})/(\d{2})/", route).groups())
    return date(y, m, d) <= date.today()


PUBLISHED_POSTS = [r for r in BLOG_POSTS if _post_is_due(r)]

ROUTES = [
    # Spanish is the default language and lives at the root; English at /en/.
    "/", "/about/", "/projects/", "/mods/", "/contact/", "/privacy/",
    "/repositories/", "/cv/",
    "/en/", "/en/about/", "/en/projects/", "/en/mods/", "/en/contact/",
    "/en/privacy/", "/en/repositories/", "/en/cv/",
    # The blog only exists in English.
    "/en/blog/", "/en/blog/search/", "/en/blog/tags/", "/en/blog/tags/hls/",
    "/en/blog/archives/", "/en/blog/faq/",
    *PUBLISHED_POSTS,
    "/en/blog/index.json", "/en/blog/index.xml",
    "/index.xml", "/sitemap.xml",
    "/propovcs2/", "/cleanyourmail/",
    "/es/", "/es/blog/", "/blog/", "/blog/2026/11/09/como-funciona-subany-video/",
    # Preserved routes outside the rebuild: /work/ is a redirect stub;
    # /cs2pov/ and /murdoku/ are standalone app pages.
    "/work/", "/cs2pov/", "/murdoku/",
]

BASE_URL = "https://jparedesds.com"

# Live GitHub/Hugging Face data (refreshed on every deploy) and the site
# config: the About and CV pages render their totals from the former, and
# the Repositories page hides params.hiddenRepos.
REPO_DATA = json.loads((ROOT / "data" / "repositories.json")
                       .read_text(encoding="utf-8"))
SITE_PARAMS = tomllib.loads((ROOT / "hugo.toml")
                            .read_text(encoding="utf-8")).get("params", {})
HIDDEN_REPOS = set(SITE_PARAMS.get("hiddenRepos", []))
HIDDEN_MODEL_TAGS = {t.lower() for t in SITE_PARAMS.get("hiddenModelTags", [])}
LIVE_TOTALS = (str(REPO_DATA["public_repos"]), str(REPO_DATA["followers"]),
               str(len(REPO_DATA["models"])))

# Task 2: EN/ES page pairs. Slugs are identical in both languages; the
# blog stays English-only and is deliberately absent from this list.
PAGE_PAIRS = [
    ("/", "/en/"),
    ("/about/", "/en/about/"),
    ("/projects/", "/en/projects/"),
    ("/mods/", "/en/mods/"),
    ("/contact/", "/en/contact/"),
    ("/privacy/", "/en/privacy/"),
    ("/repositories/", "/en/repositories/"),
    ("/cv/", "/en/cv/"),
]

# Controller ruling (Task 1 review, extended by the Task 7 review and
# the final review): these preserved static meta-refresh stubs are
# redirects, not content pages, so they may skip <main> and the
# social-card tags. The exemption is this explicit named list only;
# check_sharing() additionally proves each stub really is a noindex
# meta-refresh redirect to its approved target. The STANDALONE_PAGES
# below are likewise exempt from the social tags. Every other HTML
# route must contain <main and carry the full social tag set.
REDIRECT_STUBS = {
    "/propovcs2/",
    "/cleanyourmail/",
    "/blog/2026/11/09/como-funciona-subany-video/",
    "/es/",
    "/es/blog/",
    "/blog/",
    "/work/",
}

# Where each redirect stub must point (final review): the refresh target
# is asserted, not just its presence. Values compare after _norm().
REFRESH_TARGETS = {
    "/propovcs2/": "https://propovcs2.com/",
    "/cleanyourmail/": "https://cleanyourmail.org/",
    "/blog/2026/11/09/como-funciona-subany-video/":
        "/en/blog/2026/11/09/how-subany-video-works/?lang=es",
    "/es/": "/",
    "/es/blog/": "/en/blog/",
    "/blog/": "/en/blog/",
    "/work/": "/projects/",
}

# Preserved standalone app pages (final review): they ship their own
# markup, not the rebuilt dark shell, so they are exempt from the
# social-tag, menu, consent and footer assertions — but they are
# still routes that must exist and render <main>.
STANDALONE_PAGES = {
    "/cs2pov/",
    "/murdoku/",
}


class _RefreshParser(HTMLParser):
    """Collect url= targets from <meta http-equiv="refresh"> tags only."""

    def __init__(self):
        super().__init__()
        self.has_refresh = False
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        attrs = {name: value or "" for name, value in attrs}
        if attrs.get("http-equiv", "").strip().lower() != "refresh":
            return
        self.has_refresh = True
        for part in attrs.get("content", "").split(";"):
            part = part.strip()
            if part.lower().startswith("url="):
                target = part[4:].strip().strip("'\"")
                if target:
                    self.targets.append(target)


class _LangParser(HTMLParser):
    """Collect hreflang alternates, hreflang anchors, canonical and anchors."""

    def __init__(self):
        super().__init__()
        self.alternates = []  # (hreflang, href) from <link rel=alternate>
        self.lang_links = []  # (href, hreflang, aria-current) from <a>
        self.canonical = None
        self.anchors = []  # (href, visible text)
        self._anchor_href = None
        self._anchor_text = []

    def handle_starttag(self, tag, attrs):
        attrs = {name: value or "" for name, value in attrs}
        if tag == "link":
            rel = attrs.get("rel", "").strip().lower()
            if rel == "alternate" and attrs.get("hreflang"):
                self.alternates.append((attrs["hreflang"], attrs.get("href", "")))
            elif rel == "canonical":
                self.canonical = attrs.get("href", "")
        elif tag == "a":
            if attrs.get("hreflang"):
                self.lang_links.append(
                    (attrs.get("href", ""), attrs["hreflang"],
                     attrs.get("aria-current", "")))
            self._anchor_href = attrs.get("href", "")
            self._anchor_text = []

    def handle_data(self, data):
        if self._anchor_href is not None:
            self._anchor_text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._anchor_href is not None:
            self.anchors.append(
                (self._anchor_href, "".join(self._anchor_text).strip()))
            self._anchor_href = None


def page(route):
    """Map a route to its built file: dir routes end in index.html."""
    suffix = route + "index.html" if route.endswith("/") else route
    return ROOT / "dist" / suffix.lstrip("/")


def _norm(href):
    """Compare permalinks and root-relative URLs on equal footing."""
    if href.startswith(BASE_URL):
        return href[len(BASE_URL):] or "/"
    return href


def _has_selector(text):
    """True when the selector markup is rendered, not just its CSS.

    The .langSwitchSite styles ship in the shared <style> block on every
    page, so a bare substring match would also hit blog pages.
    """
    return 'class="langSwitchSite"' in text or "class=langSwitchSite" in text


def _site_css():
    """The site's own stylesheet(s) plus any inline <style> on the home.

    Since the 2026-11 review the custom styles ship as one minified,
    fingerprinted file (dist/css/site.min.<hash>.css) linked from every
    page instead of a <style> block repeated in each one.
    """
    parts = [path.read_text(encoding="utf-8")
             for path in sorted((ROOT / "dist" / "css").glob("site*.css"))]
    home = page("/")
    if home.is_file():
        parts += re.findall(r"<style>([\s\S]*?)</style>",
                            home.read_text(encoding="utf-8"))
    return "\n".join(parts)


def _parse(route):
    """Return (text, _LangParser) for a built HTML route, or (None, None)."""
    path = page(route)
    if not path.is_file():
        return None, None
    text = path.read_text(encoding="utf-8")
    parser = _LangParser()
    parser.feed(text)
    parser.close()
    return text, parser


def check_i18n():
    """Task 2 cross-language assertions: (label, failures) pairs."""
    checks = []

    for es_route, en_route in PAGE_PAIRS:
        failures = []
        en_text, en_parser = _parse(en_route)
        es_text, es_parser = _parse(es_route)
        if en_parser is None:
            failures.append("missing EN page " + en_route)
        if es_parser is None:
            failures.append("missing ES page " + es_route)
        if en_parser is not None and es_parser is not None:
            # Reciprocal hreflang: en, es and x-default (pointing at EN)
            # on both sides of the pair.
            for label, parser in (("EN", en_parser), ("ES", es_parser)):
                alternates = {lang: _norm(href)
                              for lang, href in parser.alternates}
                for lang, want in (("en", en_route), ("es", es_route),
                                   ("x-default", es_route)):
                    if alternates.get(lang) != want:
                        failures.append(
                            "%s page: hreflang=%s is %r, want %r"
                            % (label, lang, alternates.get(lang), want))
            # Selector links with hreflang and aria-current on the
            # active language only.
            for label, text, parser, active, other in (
                    ("EN", en_text, en_parser, en_route, es_route),
                    ("ES", es_text, es_parser, es_route, en_route)):
                if not _has_selector(text):
                    failures.append("%s page: no langSwitchSite selector" % label)
                links = {(_norm(href), lang): current
                         for href, lang, current in parser.lang_links}
                active_lang = "en" if label == "EN" else "es"
                other_lang = "es" if label == "EN" else "en"
                if links.get((active, active_lang)) != "true":
                    failures.append(
                        "%s page: active %s link lacks aria-current=true"
                        % (label, active_lang))
                if links.get((other, other_lang)) != "":
                    failures.append(
                        "%s page: inactive %s link must not set aria-current"
                        % (label, other_lang))
        checks.append(("i18n pair %s <-> %s" % (en_route, es_route), failures))

    # The blog keeps its own in-article EN/ES toggle: the site selector
    # must stay hidden on every /en/blog... page and visible on the root.
    for route in ("/en/blog/", *PUBLISHED_POSTS):
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
        elif _has_selector(text):
            failures.append("blog page must not render langSwitchSite")
        checks.append(("selector hidden on " + route, failures))
    text, _ = _parse("/")
    checks.append(("selector visible on /",
                   [] if text is not None and _has_selector(text)
                   else ["missing page or no langSwitchSite selector"]))

    # /es/blog/ is a static redirect back to the English-only blog.
    failures = []
    text, parser = _parse("/es/blog/")
    if parser is None:
        failures.append("missing /es/blog/index.html")
    else:
        refresh = _RefreshParser()
        refresh.feed(text)
        refresh.close()
        if not any(_norm(t) == "/en/blog/" for t in refresh.targets):
            failures.append("no meta refresh to /en/blog/")
        if _norm(parser.canonical or "") != "/en/blog/":
            failures.append("canonical is %r, want %s/en/blog/"
                            % (parser.canonical, BASE_URL))
        if not any(_norm(href) == "/en/blog/" and text_
                   for href, text_ in parser.anchors):
            failures.append("no visible link to /en/blog/")
    checks.append(("/es/blog/ redirect", failures))

    return checks


# Task 3: hiring strip on both home pages. Copy is the approved text,
# verbatim. Task 11: each language links its own CV (/resume.pdf EN,
# /resume-es.pdf ES). Hugo's minifier drops quotes around simple
# attribute values, so href checks accept both forms.
HIRE_COPY = {
    "/": {
        "lang": "es",
        "role": "Ingeniero de visión artificial y machine learning",
        "bio": ("Construyo sistemas de visión artificial para control de "
                "calidad industrial y productos de IA que se ejecutan en "
                "local."),
        "availability": "Madrid · Abierto a oportunidades",
        "proof": ("Visión artificial industrial desde 2024 · 10+ modelos "
                  "en Hugging Face · DocFlow en producción"),
        "proof_marker": "desde 2024",
        "cv": "Ver CV",
        "cv_url": "/cv/",
        "email": "Escríbeme",
        "projects": "Proyectos activos",
        "banned": ("cuatro años", "4 años"),
    },
    "/en/": {
        "lang": "en",
        "role": "Computer Vision & ML Engineer",
        "bio": ("I build computer-vision systems for industrial quality "
                "control and local-first AI products."),
        "availability": "Madrid · Open to opportunities",
        "proof": ("Industrial computer vision since 2024 · 10+ models on "
                  "Hugging Face · DocFlow in production"),
        "proof_marker": "since 2024",
        "cv": "View CV",
        "cv_url": "/en/cv/",
        "email": "Email me",
        "projects": "Active projects",
        "banned": ("four years", "4 years"),
    },
}

HIRE_MAILTO = ("mailto:jparedescolmenarejo@gmail.com"
               "?subject=Oportunidad%20CV%20/%20ML")


def _href_present(text, href):
    """True for href="x" and the minified unquoted href=x alike."""
    return ('href="%s"' % href) in text or ("href=" + href) in text


def _class_pos(text, name):
    """Position of class="name" / class=name, or -1 when absent."""
    for needle in ('class="%s"' % name, "class=%s>" % name,
                   "class=%s " % name):
        pos = text.find(needle)
        if pos != -1:
            return pos
    return -1


def check_hiring():
    """Task 3 hiring-strip assertions: (label, failures) pairs."""
    checks = []

    for route, copy in HIRE_COPY.items():
        failures = []
        text, parser = _parse(route)
        if parser is None:
            checks.append(("hiring strip " + route, ["missing page"]))
            continue

        lang = copy["lang"]
        if not (("<html lang=%s>" % lang) in text
                or ('<html lang="%s">' % lang) in text):
            failures.append("html lang is not %r" % lang)
        for key in ("role", "bio", "availability", "proof", "projects"):
            # The minifier may render & as &amp; or bare; accept both.
            wanted = copy[key]
            if wanted not in text and wanted.replace("&", "&amp;") not in text:
                failures.append("missing %s copy: %r" % (key, wanted))
        if copy["proof_marker"] not in text:
            failures.append("proof lacks %r" % copy["proof_marker"])
        lowered = text.casefold()
        for phrase in copy["banned"]:
            if phrase.casefold() in lowered:
                failures.append("banned phrase present: %r" % phrase)
        # The role is a real h2 in the heading outline (final review),
        # not a styled paragraph.
        if re.search(r'<h2\b[^>]*\bclass=(?:"profileRole"'
                     r'|profileRole(?=[\s>]))', text) is None:
            failures.append("role is not an h2.profileRole")
        if re.search(r'<p\b[^>]*\bclass=(?:"profileRole"'
                     r'|profileRole(?=[\s>]))', text) is not None:
            failures.append("role still rendered as p.profileRole")
        for cls in ("hireStrip", "hireAvailability", "hireProof",
                    "hireActions"):
            if _class_pos(text, cls) == -1:
                failures.append("no .%s markup" % cls)

        # CV button: labelled "View CV"/"Ver CV" (it opens a page, it does
        # not download a file) and linked to the CV page, where the PDF
        # lives.
        cv_url = copy["cv_url"]
        if not _href_present(text, cv_url):
            failures.append('no href="%s"' % cv_url)
        if not any(_norm(href) == cv_url and label == copy["cv"]
                   for href, label in parser.anchors):
            failures.append("no CV button labelled %r" % copy["cv"])

        # Email button: mailto with the approved subject.
        if not _href_present(text, HIRE_MAILTO):
            failures.append("no mailto with subject: %s" % HIRE_MAILTO)
        if not any(href == HIRE_MAILTO and label == copy["email"]
                   for href, label in parser.anchors):
            failures.append("no email button labelled %r" % copy["email"])

        # Role and proof must render before the active-project chips.
        role_pos = text.find(copy["role"])
        if role_pos == -1:
            role_pos = text.find(copy["role"].replace("&", "&amp;"))
        proof_pos = text.find(copy["proof"])
        chips_pos = _class_pos(text, "activeProjects")
        if not (-1 < role_pos < proof_pos < chips_pos):
            failures.append(
                "order wrong: role@%d proof@%d chips@%d"
                % (role_pos, proof_pos, chips_pos))
        checks.append(("hiring strip " + route, failures))

    # The CV link targets must actually ship, in both languages.
    failures = []
    for name in ("resume.pdf", "resume-es.pdf"):
        if not (ROOT / "dist" / name).is_file():
            failures.append("dist/%s missing" % name)
    checks.append(("CV PDFs shipped", failures))

    # Mobile CV/email buttons keep a 44px touch target (final review):
    # min-height:44px must sit in the .hireActions a rule inside the
    # max-width:768px media query, not in the desktop rule.
    failures = []
    text, _ = _parse("/")
    if text is None:
        failures.append("missing page")
    else:
        css = _site_css()
        found = False
        for m in re.finditer(r"@media[^{]*\{", css):
            if "max-width:768px" not in re.sub(r"\s+", "", m.group(0)):
                continue
            body = _brace_body(css, m.end() - 1)
            if body is None:
                continue
            compact = re.sub(r"\s+", "", body)
            pos = compact.find(".hireActionsa{")
            if pos == -1:
                continue
            rule = _brace_body(compact, pos + len(".hireActionsa"))
            if rule and "min-height:44px" in rule:
                found = True
        if not found:
            failures.append("no min-height:44px in the mobile "
                            ".hireActions a rule")
    checks.append(("hire buttons mobile touch target", failures))
    return checks


# Mods section (2026-12-30): one gallery card per mod, with the same
# card markup as Projects, newest repository first. Each card links its
# blog post, its Steam Workshop page and its folder in the public
# showcase, jparedesDS/game-mods. The source repositories are private:
# no page may link them.
MOD_ROUTES = {"/mods/": "es", "/en/mods/": "en"}
WORKSHOP = "https://steamcommunity.com/sharedfiles/filedetails/?id="
MODS_REPO = "https://github.com/jparedesDS/game-mods"
MODS_FOLDER = MODS_REPO + "/tree/main/counter-strike-2/"
MODS = (
    {"image": "scoutzknivez-gravity-v2.jpg", "date": "2026-12",
     "links": ("/en/blog/2026/12/30/scoutzknivez-gravity-v2/",
               WORKSHOP + "3866585646",
               MODS_FOLDER + "scoutzknivez_gravity_v2",
               "https://propovcs2.com/")},
    {"image": "he-tennis-cs2.jpg", "date": "2026-12",
     "links": ("/en/blog/2026/12/30/he-tennis-cs2/",
               WORKSHOP + "3866268084",
               MODS_FOLDER + "he_tennis_cs2",
               "https://propovcs2.com/")},
    {"image": "he-tennis.jpg", "date": "2026-12",
     "links": ("/en/blog/2026/12/30/he-tennis/",
               WORKSHOP + "3866267780",
               MODS_FOLDER + "he_tennis",
               "https://propovcs2.com/")},
    {"image": "propovcs2-lab-night.png", "date": "2026-12",
     "links": ("/en/blog/2026/12/30/propovcs2-lab/",
               WORKSHOP + "3866184653",
               MODS_FOLDER + "propovcs2-lab",
               "https://propovcs2.com/")},
)
PRIVATE_MOD_REPOS = ("github.com/jparedesDS/propovcs2-lab",
                     "github.com/jparedesDS/he_tennis",
                     "github.com/jparedesDS/he_tennis_cs2",
                     "github.com/jparedesDS/scoutzknivez_gravity_v2")
# Home page (2026-12-30): a "Mods" chip row under the active projects,
# with the same markup, one chip per mod linked to its Steam Workshop
# page in a new tab.
HOME_MODS = {"/": "Mods", "/en/": "Mods"}
HOME_MOD_LINKS = [
    ("PROPOVCS2 LAB", WORKSHOP + "3866184653"),
    ("he_tennis", WORKSHOP + "3866267780"),
    ("he_tennis_cs2", WORKSHOP + "3866268084"),
    ("scoutzknivez_gravity_v2", WORKSHOP + "3866585646"),
]


def check_mods():
    """Mods gallery, menu entry and private-repo assertions."""
    checks = []
    for route, lang in MOD_ROUTES.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("mods " + route, ["missing page"]))
            continue
        if _class_pos(text, "projectGallery") == -1:
            failures.append("no .projectGallery markup")
        if not re.search(r'<main\b[^>]*class="main mainWide"', text):
            failures.append("does not use the wide container")
        rows = re.findall(
            r'<section\b[^>]*\bclass=(?:"projectRow[^"]*"|projectRow(?=[\s>]))'
            r'[\s\S]*?</section>', text)
        if not _href_present(text, MODS_REPO):
            failures.append("intro does not link " + MODS_REPO)
        if len(rows) != len(MODS):
            failures.append("expected %d mod rows, found %d"
                            % (len(MODS), len(rows)))
        for index, (row, mod) in enumerate(zip(rows, MODS)):
            tags = re.findall(r"<img\b[^>]*>", row)
            if len(tags) != 1:
                failures.append("row %d has %d images" % (index + 1, len(tags)))
            else:
                src = _attr(tags[0], "src") or ""
                if src != "/images/" + mod["image"]:
                    failures.append("row %d image %r" % (index + 1, src))
                elif not (ROOT / "dist" / src.lstrip("/")).is_file():
                    failures.append("row %d image missing: %s"
                                    % (index + 1, src))
                if not (_attr(tags[0], "alt") or "").strip():
                    failures.append("row %d image lacks alt text" % (index + 1))
            for name in ("projectBody", "projectChips", "projectLinks"):
                if _class_pos(row, name) == -1:
                    failures.append("row %d lacks .%s" % (index + 1, name))
            date_match = re.search(
                r'<p\b[^>]*\bclass=(?:"projectDate"|projectDate(?=[\s>]))'
                r'[^>]*>([^<]*)</p>', row)
            if date_match is None or date_match.group(1).strip() != mod["date"]:
                failures.append("row %d date is not %s" % (index + 1, mod["date"]))
            for url in mod["links"]:
                if lang == "en" and url.startswith("/en/blog/"):
                    url += "?lang=en"
                if not _href_present(row, url):
                    failures.append("row %d misses link %s" % (index + 1, url))
            private = "Código privado" if lang == "es" else "Private code"
            if "<li>%s</li>" % private not in row:
                failures.append("row %d is not labelled %s"
                                % (index + 1, private))
        checks.append(("mods " + route, failures))

    # Every page with the site header lists ~/mods between ~/projects
    # and ~/repos, pointing at the mods page of its language.
    failures = []
    for route in MENU_ROUTES:
        text, _ = _parse(route)
        if text is None:
            failures.append("%s: missing page" % route)
            continue
        nav = re.search(r'<nav\b[^>]*\bid=(?:"site-menu"|site-menu)[\s\S]*?</nav>',
                        text)
        labels = re.findall(r">~/([a-z]+)<", nav.group(0)) if nav else []
        if labels[:3] != ["about", "projects", "mods"] or "repos" not in labels:
            failures.append("%s: menu order %r" % (route, labels))
        want = "/en/mods/" if route.startswith("/en/") else "/mods/"
        if nav is None or not _href_present(nav.group(0), want):
            failures.append("%s: ~/mods does not link %s" % (route, want))
    checks.append(("mods menu entry", failures))

    for route, label in HOME_MODS.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("home mods row " + route, ["missing page"]))
            continue
        blocks = re.findall(
            r'<div\b[^>]*\bclass=(?:"activeProjects"|activeProjects(?=[\s>]))'
            r'[\s\S]*?</div>\s*</div>', text)
        if len(blocks) != 2:
            failures.append("expected 2 chip rows, found %d" % len(blocks))
        else:
            row = blocks[1]
            found = re.search(r'class=(?:"activeProjectsLabel"|activeProjectsLabel)'
                              r'[^>]*>([^<]*)<', row)
            if found is None or found.group(1).strip() != label:
                failures.append("second row label is not %r" % label)
            anchors = re.findall(r'<a\b[^>]*\bhref=("[^"]*"|[^\s>]+)[^>]*>([^<]*)<',
                                 row)
            got = [(name.strip(), href.strip('"').replace("&amp;", "&"))
                   for href, name in anchors]
            if got != HOME_MOD_LINKS:
                failures.append("mod chips %r, want %r" % (got, HOME_MOD_LINKS))
            safe = re.findall(r'<a\b[^>]*\btarget="?_blank"?[^>]*'
                              r'\brel="noopener noreferrer"', row)
            if len(safe) != len(HOME_MOD_LINKS):
                failures.append("mod chips must open a new tab with "
                                "rel=noopener noreferrer")
        checks.append(("home mods row " + route, failures))

    failures = []
    for path in (ROOT / "dist").rglob("*.html"):
        body = path.read_text(encoding="utf-8", errors="replace")
        for repo in PRIVATE_MOD_REPOS:
            if repo in body:
                failures.append("%s links the private repo %s"
                                % (path.relative_to(ROOT), repo))
    checks.append(("mods private repos not linked", failures))
    return checks


# Task 4: visual projects gallery. One column of eleven uniform cards,
# each with a local image, alt text and live links, in both languages.
# The main work (industrial vision) leads as a featured card; the rest
# follow newest first. The Polymarket bot is no longer listed.
PROJECT_IMAGES = {
    "/projects/": (
        "vision-welding-thumb.jpg", "aprovamossos.png",
        "case-subany.png", "cleanyourphone-thumb.png", "cleanyourmail.png",
        "propov-cs2.png", "case-docflow-es.svg",
        "cs2-weapons.svg", "erp-desktop.svg", "hltv-dark.png", "mydxf.png",
    ),
    "/en/projects/": (
        "vision-welding-thumb.jpg", "aprovamossos.png",
        "case-subany.png", "cleanyourphone-thumb.png", "cleanyourmail.png",
        "propov-cs2.png", "case-docflow.svg",
        "cs2-weapons.svg", "erp-desktop.svg", "hltv-dark.png", "mydxf.png",
    ),
}
PROJECT_FEATURED_LABEL = {"/projects/": "Trabajo principal",
                          "/en/projects/": "Main work"}
# Repository creation dates as shown on each card: the featured card
# first, then newest first.
PROJECT_DATES = (
    "2024-11", "2026-11", "2026-11", "2026-10", "2026-10", "2026-09", "2026-05",
    "2025-04", "2024-09", "2024-09", "2024-05",
)
# Cards past the dated ones (DocuControl) carry no date at all: an
# "Unknown date" label read as an error on the page.
# The ERP card links its repository, whose name carries the client's
# name; the visible text never does.
ERP_REPO = "https://github.com/jparedesDS/ERP_EIPSA"
PROJECT_URLS = (
    "https://huggingface.co/jparedesDS",
    "https://github.com/jparedesDS/object-detection-models",
    "https://github.com/jparedesDS/docflow",
    "https://aprovamossos.cat/",
    "https://subany.site/",
    "https://github.com/jparedesDS",
    "/en/blog/2026/11/09/how-subany-video-works/",
    "https://www.cleanyourphone.org/",
    "https://www.cleanyourmail.org/",
    "https://propovcs2.com/",
    "https://www.youtube.com/@Pro.POV.CS2",
    "https://www.tiktok.com/@propov_cs2",
    "https://github.com/jparedesDS/hltv-scraper",
    "https://github.com/jparedesDS/extract-data-dxf",
    "https://github.com/jparedesDS/cs2-yolo12m-weapon-detection",
    ERP_REPO,
)
HOW_IT_WORKS = "/en/blog/2026/11/09/how-subany-video-works/"
# The featured card links the two industrial write-ups (English pages
# add ?lang=en) instead of an archived repository.
PROJECT_WRITEUPS = ("/en/blog/2026/11/23/welding-defects-detection/",
                    "/en/blog/2026/11/25/fluorescent-penetrant-inspection/")
PROJECT_GONE = ("https://github.com/jparedesDS/polymarket-autobetting",
                "polymarket.png",
                "https://github.com/jparedesDS/welding-defects-detection",
                # subany.video 301-redirects to subany.site (2026-11).
                "https://subany.video/",
                # CS2 VRS Predictions and ClutchBot.ai left the page
                # (2026-11-30); HLTV uses its dark-background thumbnail.
                "cs2-vrs.svg", "cs2ai.svg", "myhltv.png",
                "CS2 VRS Predictions", "ClutchBot",
                # DocuControl gave its place to the ERP (2026-12-01).
                "docucontrol.png", "DocuControl")
PROJECT_LEGACY = ("caseList", "caseMedia", "caseChips", "class=case",
                  "class=\"case\"")
DEAD_OCR_REPO = "https://github.com/jparedesDS/OCR-Identification-CS2-Weapons"
LIVE_WEAPON_REPO = (
    "https://github.com/jparedesDS/cs2-yolo12m-weapon-detection")
SHIPPED_CASE_IMAGES = ("case-docflow.svg", "case-docflow-es.svg",
                       "case-subany.png")


def _attr(tag, name):
    """Attribute value from a raw start tag, quoted or minified-bare."""
    match = re.search(r'\b%s=(?:"([^"]*)"|([^\s>]+))' % name, tag)
    if match is None:
        return None
    return match.group(1) if match.group(1) is not None else match.group(2)


def check_projects():
    """Gallery assertions: dated, ordered cards with image, alt and links."""
    checks = []
    for route, images in PROJECT_IMAGES.items():
        failures = []
        text, parser = _parse(route)
        if text is None:
            checks.append(("projects " + route, ["missing page"]))
            continue
        if _class_pos(text, "projectGallery") == -1:
            failures.append("no .projectGallery markup")
        rows = re.findall(
            r'<section\b[^>]*\bclass=(?:"projectRow[^"]*"|projectRow(?=[\s>]))'
            r'[\s\S]*?</section>', text)
        if len(rows) != 11:
            failures.append("expected 11 project rows, found %d" % len(rows))
        if rows and "projectFeatured" not in rows[0].split(">", 1)[0]:
            failures.append("the first card is not the featured one")
        if sum("projectFeatured" in r.split(">", 1)[0] for r in rows) != 1:
            failures.append("expected exactly one featured card")
        for index, row in enumerate(rows):
            tags = re.findall(r"<img\b[^>]*>", row)
            if len(tags) != 1:
                failures.append("row %d has %d images" % (index + 1, len(tags)))
                continue
            tag = tags[0]
            src = _attr(tag, "src") or ""
            expected = "/images/" + images[index]
            if src != expected:
                failures.append("row %d image %r, expected %r"
                                % (index + 1, src, expected))
            alt = (_attr(tag, "alt") or "").strip()
            if not alt:
                failures.append("row %d image lacks alt text" % (index + 1))
            if src.startswith("/images/"):
                if not (ROOT / "dist" / src.lstrip("/")).is_file():
                    failures.append("row %d image missing: %s" % (index + 1, src))
            if _class_pos(row, "projectBody") == -1:
                failures.append("row %d lacks .projectBody" % (index + 1))
            if _class_pos(row, "projectChips") == -1:
                failures.append("row %d lacks .projectChips" % (index + 1))
            if _class_pos(row, "projectLinks") == -1:
                failures.append("row %d lacks .projectLinks" % (index + 1))
            img_pos = row.find("<img")
            body_pos = _class_pos(row, "projectBody")
            if img_pos == -1 or body_pos == -1 or img_pos > body_pos:
                failures.append("row %d image is not before the text" % (index + 1))
            date_match = re.search(
                r'<p\b[^>]*\bclass=(?:"projectDate"|projectDate(?=[\s>]))'
                r'[^>]*>([^<]*)</p>', row)
            if index >= len(PROJECT_DATES):
                if date_match is not None:
                    failures.append("row %d should be undated, shows %r"
                                    % (index + 1, date_match.group(1).strip()))
            elif date_match is None:
                failures.append("row %d lacks a creation date" % (index + 1))
            else:
                expected_date = PROJECT_DATES[index]
                if index == 0:
                    expected_date += " · " + PROJECT_FEATURED_LABEL[route]
                if date_match.group(1).strip() != expected_date:
                    failures.append("row %d date %r, expected %r"
                                    % (index + 1, date_match.group(1).strip(),
                                       expected_date))
        private_label = "privado" if route == "/projects/" else "private"
        # Aprova Mossos, subany.site, Pro POV CS2 and DocFlow are private.
        if len(re.findall(private_label, text, re.I)) < 6:
            failures.append("private/internal projects are not labelled")
        for url in PROJECT_URLS + PROJECT_WRITEUPS:
            # English pages send readers to the English articles.
            if route.startswith("/en/") and url.startswith("/en/blog/"):
                url += "?lang=en"
            if not _href_present(text, url):
                failures.append("missing project link: " + url)
        for gone in PROJECT_GONE:
            if gone in text:
                failures.append("no longer listed, but present: " + gone)
        if _href_present(text, DEAD_OCR_REPO):
            failures.append("dead OCR repository link present")
        if not _href_present(text, LIVE_WEAPON_REPO):
            failures.append("live weapon-detection link missing")
        main = _main_html(text) or ""
        if "EIPSA" in main.replace(ERP_REPO, ""):
            failures.append("client name present in the Projects page")
        lowered = text.casefold()
        for legacy in PROJECT_LEGACY:
            if legacy.casefold() in lowered:
                failures.append("old case-study markup present: " + legacy)
        other = "/en/projects/" if route == "/projects/" else "/projects/"
        for name in PROJECT_IMAGES[other]:
            if name.endswith("-es.svg") or name in ("case-vision.svg",
                                                    "case-docflow.svg"):
                if "/images/" + name in text:
                    failures.append("foreign-language image: " + name)
        checks.append(("projects " + route, failures))

    failures = []
    for name in SHIPPED_CASE_IMAGES:
        path = ROOT / "dist" / "images" / name
        if not path.is_file():
            failures.append("dist/images/%s missing" % name)
            continue
        if name.endswith(".svg"):
            svg = path.read_text(encoding="utf-8")
            if 'width="1200"' not in svg or 'height="675"' not in svg:
                failures.append("%s is not 1200x675" % name)
        else:
            data = path.read_bytes()
            size = (int.from_bytes(data[16:20], "big"),
                    int.from_bytes(data[20:24], "big"))
            if data[:8] != b"\x89PNG\r\n\x1a\n" or size != (1200, 675):
                failures.append("%s is not a 1200x675 PNG" % name)
    checks.append(("project images shipped 1200x675", failures))
    return checks


# Task 5: About aligned with the CV. Figures are fixed by the plan; the
# EIPSA tenure is "since 2024" — never "four years"/"4 years" or the ES
# equivalents. Kaggle is a "bronze medal", never a podium place. Task
# 11: the ES CV link points at /resume-es.pdf, EN keeps /resume.pdf.
# Review round 1: facts are scoped to the section that owns them and
# matched as distinctive phrases, so a figure mentioned elsewhere on the
# page (Tableau in Stack, DocFlow in Projects, Kaggle in Contact) cannot
# mask a deleted bullet. "95%+" keeps its plus; the approved ES wording
# is "al menos el 95%".
ABOUT_INTRO_FACTS = {
    "/about/": [("Idiomas:",), ("nativo",), ("B2",)],
    "/en/about/": [("Languages:",), ("native",), ("B2",)],
}
ABOUT_SCOPE_FACTS = {
    "/about/": {
        "Experiencia": [
            ("DocFlow",),
            ("SaaS interno en producción",),
            ("21 routers",),
            ("24 capas de servicio",),
            ("24 pantallas",),
            ("80% menos de tiempo de procesado manual",),
            ("500+ documentos entrantes al mes",),
            ("Cuadros de mando en Tableau para el seguimiento de la "
             "documentación de proyectos",),
            ("10.000+", "10,000+"),
            ("25%",),
            ("50+",),
            ("95%+", "al menos el 95%"),
        ],
        "Código abierto": [
            (LIVE_TOTALS[0] + " repositorios públicos",),
            (LIVE_TOTALS[1] + " seguidores",),
            (LIVE_TOTALS[2] + " modelos",),
            ("Kaggle",),
            ("medalla de bronce en clasificación de imágenes multietiqueta",),
            ("ResNet152",),
        ],
    },
    "/en/about/": {
        "Experience": [
            ("DocFlow",),
            ("internal SaaS in production",),
            ("21 API routers",),
            ("24 service layers",),
            ("24 frontend screens",),
            ("80% less manual processing time",),
            ("500+ incoming documents per month",),
            ("Tableau dashboards for project documentation tracking",),
            ("10,000+",),
            ("25%",),
            ("50+",),
            ("95%+",),
        ],
        "Open source": [
            (LIVE_TOTALS[0] + " public repositories",),
            (LIVE_TOTALS[1] + " followers",),
            (LIVE_TOTALS[2] + " computer-vision models",),
            ("Kaggle",),
            ("bronze medal in multilabel image classification",),
            ("ResNet152",),
        ],
    },
}
ABOUT_SECTIONS = {
    "/about/": ("Proyectos", "Código abierto", "Tecnologías", "Experiencia",
                "Formación"),
    "/en/about/": ("Projects", "Open source", "Stack", "Experience",
                   "Education"),
}
ABOUT_BANNED = ("four years", "4 years", "cuatro años", "4 años",
                "3rd place", "3er puesto", "tercer puesto",
                # Old hand-written totals: the page renders live ones.
                "33+", "268+")


def _section_html(text, heading):
    """HTML of the h2 section titled `heading`, up to the next h2."""
    start = re.search(r"<h2\b[^>]*>\s*%s\s*</h2>" % re.escape(heading), text)
    if start is None:
        return None
    rest = text[start.end():]
    nxt = rest.find("<h2")
    return rest if nxt == -1 else rest[:nxt]


def check_about():
    """Task 5 About/CV assertions: (label, failures) pairs."""
    checks = []

    for route, intro_facts in ABOUT_INTRO_FACTS.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("about " + route, ["missing page"]))
            continue

        for alternatives in intro_facts:
            if not any(alt in text for alt in alternatives):
                failures.append("missing fact: %s" % " / ".join(alternatives))
        for heading, facts in ABOUT_SCOPE_FACTS[route].items():
            section = _section_html(text, heading)
            if section is None:
                failures.append("missing section: %r" % heading)
                continue
            for alternatives in facts:
                if not any(alt in section for alt in alternatives):
                    failures.append("missing fact in %s: %s"
                                    % (heading, " / ".join(alternatives)))
        lowered = text.casefold()
        for phrase in ABOUT_BANNED:
            if phrase.casefold() in lowered:
                failures.append("banned phrase present: %r" % phrase)
        if route == "/about/" and "provisional" in lowered:
            failures.append("provisional stub notice still present")
        for name in ABOUT_SECTIONS[route]:
            if re.search(r"<h2\b[^>]*>\s*%s\s*</h2>" % re.escape(name),
                         text) is None:
                failures.append("missing h2 section: %r" % name)

        # CV link sits right under the intro paragraph: after the h1 and
        # before the first section h2. Each language links its own PDF.
        cv_url = "/resume-es.pdf" if route == "/about/" else "/resume.pdf"
        cv = re.search(
            r'<a\b[^>]*href=(?:"%s"|%s)[^>]*>'
            % (re.escape(cv_url), re.escape(cv_url)), text)
        h1_pos = text.find("<h1")
        h2_pos = text.find("<h2")
        if cv is None:
            failures.append('no href="%s"' % cv_url)
        elif not (-1 < h1_pos < cv.start() < h2_pos):
            failures.append(
                "CV link not between h1 and first h2: h1@%d cv@%d h2@%d"
                % (h1_pos, cv.start(), h2_pos))

        # Legacy deep links (/about/#projects) keep resolving.
        if 'id="projects"' not in text and "id=projects" not in text:
            failures.append('no id="projects" anchor')
        checks.append(("about " + route, failures))

    return checks


# Final review: the positioning is Computer Vision & ML, not the old
# "data scientist and AI engineer" wording. The About intros and the
# global sitedescription (localized per language) carry the approved
# copy, and the old wording must be gone from every built page.
SITE_DESCRIPTIONS = {
    "en": ("Computer Vision & ML Engineer in Madrid. Industrial quality "
           "control and local-first AI products."),
    "es": ("Ingeniero de visión artificial y machine learning en Madrid. "
           "Control de calidad industrial y productos de IA que funcionan "
           "en local."),
}
POSITIONING_OLD = ("data scientist and ai engineer",
                   "científico de datos e ingeniero de ia")
POSITIONING_INTROS = {
    "/about/": ("Soy ingeniero de visión artificial y machine learning, y "
                "vivo en Madrid."),
    "/en/about/": "I am a computer vision and ML engineer based in Madrid.",
    "/en/blog/faq/": "a computer vision and ML engineer in Madrid",
}
# Pages that inherit the global sitedescription (no description of
# their own in front matter), mapped to the language they must use:
# the two home pages, plus the noindex listings (SEO: indexable pages
# each carry their own description, see PAGE_DESCRIPTIONS).
DESCRIPTION_ROUTES = {
    "/": "es", "/en/": "en",
    "/en/blog/search/": "en",
    "/en/blog/tags/": "en", "/en/blog/tags/hls/": "en",
    "/en/blog/archives/": "en",
}
# SEO: every other indexable page has its own meta description, verbatim
# from its front matter (articles use their description_es, checked
# through the BlogPosting JSON-LD in check_seo).
PAGE_DESCRIPTIONS = {
    "/about/": ("Jose Paredes, ingeniero de visión artificial y machine "
                "learning en Madrid: inspección industrial en EIPSA y "
                "productos de IA que funcionan en local."),
    "/projects/": ("Proyectos de Jose Paredes: detectores YOLO para "
                   "inspección de soldadura y penetrantes, Aprova Mossos, "
                   "subany.site, "
                   "CleanYourMail, CleanYourPhone, Pro POV CS2 y DocFlow."),
    "/mods/": ("Mapas de Jose Paredes para Counter-Strike 2, gratis en la "
               "workshop de Steam: PROPOVCS2 LAB, para entrenar la "
               "puntería, y los clásicos de CS 1.6 he_tennis y "
               "scoutzknivez_gravity_v2."),
    "/repositories/": ("Todos los repositorios públicos de GitHub y los "
                       "modelos de visión artificial en Hugging Face de "
                       "Jose Paredes, en un solo lugar."),
    "/contact/": ("Contacta con Jose Paredes, ingeniero de visión artificial "
                  "y machine learning en Madrid: correo, LinkedIn, GitHub y "
                  "Hugging Face. "
                  "Abierto a proyectos de IA."),
    "/cv/": ("CV de Jose Paredes Colmenarejo, ingeniero de visión artificial "
             "y machine learning: experiencia en EIPSA, formación, "
             "habilidades, proyectos "
             "y premios. Descarga en PDF."),
    "/privacy/": ("Privacidad en jparedesds.com: qué datos se recogen al "
                  "visitar el sitio, Google Analytics solo con tu "
                  "consentimiento y cómo rechazarlo."),
    "/en/about/": ("Jose Paredes, Computer Vision & ML Engineer in Madrid: "
                   "industrial inspection models at EIPSA, local-first AI "
                   "products and the stack behind them."),
    "/en/projects/": ("Projects by Jose Paredes: YOLO detectors for weld and "
                      "penetrant inspection, Aprova Mossos, subany.site, "
                      "CleanYourMail, "
                      "CleanYourPhone, Pro POV CS2 and DocFlow."),
    "/en/mods/": ("Maps for Counter-Strike 2 by Jose Paredes, free on the "
                  "Steam Workshop: PROPOVCS2 LAB, to train your aim, and "
                  "the CS 1.6 classics he_tennis and "
                  "scoutzknivez_gravity_v2."),
    "/en/repositories/": ("Every public GitHub repository and computer "
                          "vision model on Hugging Face by Jose Paredes, in "
                          "one place."),
    "/en/contact/": ("Contact Jose Paredes, Computer Vision & ML Engineer in "
                     "Madrid, by email, LinkedIn, GitHub or Hugging Face. "
                     "Open to AI and computer vision work."),
    "/en/cv/": ("CV of Jose Paredes Colmenarejo, Computer Vision & ML "
                "Engineer: experience at EIPSA, education, skills, projects "
                "and awards. PDF download."),
    "/en/privacy/": ("Privacy at jparedesds.com: what is collected when you "
                     "visit, Google Analytics only with your consent, and "
                     "how to opt out."),
    "/en/blog/": ("Blog by Jose Paredes on computer vision, ML and data: "
                  "YOLO for industrial inspection, esports analytics and "
                  "local-first AI, in Spanish and English."),
    "/en/blog/faq/": ("About the blog by Jose Paredes: who writes it, what "
                      "it covers, reusing the code, how to get in touch and "
                      "how the Spanish and English versions work."),
}


def check_positioning():
    """Final-review positioning assertions: (label, failures) pairs."""
    checks = []

    # The old wording is gone from every built HTML page.
    failures = []
    for route in ROUTES:
        if not route.endswith(("/", ".html")):
            continue
        text, _ = _parse(route)
        if text is None:
            continue  # missing files already fail in check_route
        lowered = text.casefold()
        for phrase in POSITIONING_OLD:
            if phrase in lowered:
                failures.append("%s still says %r" % (route, phrase))
    checks.append(("old positioning gone", failures))

    # The new intros are present, verbatim.
    for route, intro in POSITIONING_INTROS.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            failures.append("missing page")
        elif intro not in text:
            failures.append("missing intro: %r" % intro)
        checks.append(("positioning intro " + route, failures))

    # The inherited meta description is the approved sitedescription,
    # in the page's own language (ES pages no longer inherit the EN
    # one).
    for route, lang in DESCRIPTION_ROUTES.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            failures.append("missing page")
        else:
            values = _meta_values(text, "name", "description")
            want = SITE_DESCRIPTIONS[lang]
            if len(values) != 1:
                failures.append("meta description appears %d times, "
                                "want 1" % len(values))
            elif unescape(values[0]) != want:
                failures.append("meta description is %r, want %r"
                                % (values[0], want))
        checks.append(("sitedescription " + route, failures))

    return checks


# Task 6: the Contact pages open with the approved availability line and
# link the email with a prefilled subject. The subject is the plan's value
# and is NOT translated: both languages must carry the very same string.
# Availability dates, salary figures, work-mode and relocation claims are
# not approved, so they are banned on both pages.
CONTACT_COPY = {
    "/contact/": {
        "lang": "es",
        "availability": "Madrid · Abierto a oportunidades",
        "intro": ("proyectos de IA, de visión artificial y de productos que "
                  "funcionan en local"),
    },
    "/en/contact/": {
        "lang": "en",
        "availability": "Madrid · Open to opportunities",
        "intro": ("select AI, computer-vision and local-first product "
                  "work"),
    },
}
CONTACT_MAILTO = ("mailto:jparedescolmenarejo@gmail.com"
                  "?subject=Oportunidad%20CV%20/%20ML")
CONTACT_EMAIL = "jparedescolmenarejo@gmail.com"
# Same networks and same products on both pages (plan, Task 6 Step 2).
# The email link is checked separately (its href carries the subject).
CONTACT_NETWORKS = (
    "https://github.com/jparedesDS",
    "https://www.linkedin.com/in/jparedesDS/",
    "https://x.com/xhitoCS",
    "https://www.instagram.com/xhitoCS/",
    "https://huggingface.co/jparedesDS",
    "https://www.kaggle.com/joseparedesc",
)
# Contact no longer repeats the project cards shown on the home page and
# on Projects (2026-11 review): it points to the CV, Projects and
# Repositories instead.
CONTACT_POINTERS = {
    "/contact/": ("/cv/", "/resume-es.pdf", "/projects/", "/repositories/"),
    "/en/contact/": ("/en/cv/", "/resume.pdf", "/en/projects/",
                     "/en/repositories/"),
}
CONTACT_BANNED = (
    "salary", "salario", "remuneración", "remuneracion",
    "relocation", "relocate", "mudarse", "trasladarse",
    "immediately", "inmediatamente",
    "presencial", "híbrido", "hibrido", "hybrid",
    "onsite", "on-site", "remote", "remoto",
)


def _main_html(text):
    """HTML inside <main>...</main>: the page copy, without the chrome."""
    match = re.search(r"<main\b[^>]*>([\s\S]*?)</main>", text)
    return match.group(1) if match else None


def _visible_text(html):
    """Visible text of an HTML fragment (tags stripped, entities decoded)."""
    return unescape(re.sub(r"<[^>]+>", "", html)).strip()


def _lead_paragraph(text):
    """HTML of the first <p> after the page h1 (the content lead).

    Returns None when the page has no h1, or no paragraph after it: the
    caller then fails loudly instead of matching a paragraph that belongs
    to the site chrome.
    """
    h1 = re.search(r"<h1\b", text)
    if h1 is None:
        return None
    para = re.search(r"<p[ >]", text[h1.end():])
    if para is None:
        return None
    start = h1.end() + para.start()
    end = text.find("</p>", start)
    return None if end == -1 else text[start:end]


def check_contact():
    """Task 6 Contact assertions: (label, failures) pairs."""
    checks = []

    for route, copy in CONTACT_COPY.items():
        failures = []
        text, parser = _parse(route)
        if parser is None:
            checks.append(("contact " + route, ["missing page"]))
            continue

        # The page copy is the <main> region. The claim checks below are
        # scoped to it, so nav, footer and script text cannot trip them.
        main = _main_html(text)
        if main is None:
            failures.append("no <main> region")
            main = ""

        # The lead paragraph starts with the approved availability line.
        lead = _lead_paragraph(text)
        if lead is None:
            failures.append("no lead paragraph after the h1")
        else:
            visible = _visible_text(lead)
            if not visible.startswith(copy["availability"]):
                failures.append("lead does not start with availability: %r"
                                % copy["availability"])
            if copy["intro"] not in visible:
                failures.append("lead lacks: %r" % copy["intro"])
        # Availability is stated once in the page copy. The count is
        # scoped to <main>: the head's social-card alt quotes the
        # card's own availability line (final review).
        if main.count(copy["availability"]) != 1:
            failures.append("availability appears %d times, want 1"
                            % main.count(copy["availability"]))

        # No availability date is approved: none anywhere in the copy.
        if re.search(r"\b(19|20)\d{2}\b", _visible_text(main)):
            failures.append("page copy contains a date (not approved)")

        # The page language must match the copy.
        match = re.search(r"<html[^>]*\blang=(\"([^\"]*)\"|([^\s>]+))", text)
        lang_value = ""
        if match is not None:
            lang_value = match.group(2) or match.group(3) or ""
        if not lang_value.startswith(copy["lang"]):
            failures.append("html lang is %r, want %r"
                            % (lang_value, copy["lang"]))

        # The email link carries the plan's prefilled subject.
        if not _href_present(text, CONTACT_MAILTO):
            failures.append("no mailto with subject: %s" % CONTACT_MAILTO)
        if not any(href == CONTACT_MAILTO and label == CONTACT_EMAIL
                   for href, label in parser.anchors):
            failures.append("no email link labelled %r" % CONTACT_EMAIL)

        # Same networks and same products on both pages.
        for url in CONTACT_NETWORKS:
            if not _href_present(text, url):
                failures.append("network link missing: %s" % url)
        for url in CONTACT_POINTERS[route]:
            if not _href_present(main, url):
                failures.append("no link to %s" % url)
        if "contactProject" in main:
            failures.append("project cards are back on the contact page")
        if not _href_present(text, "https://buymeacoffee.com/jparedesds"):
            failures.append("Buy me a coffee link missing")
        if not _href_present(text, "https://ko-fi.com/jparedesds"):
            failures.append("Ko-fi link missing")

        # Unapproved claims are scanned in the page copy only.
        lowered = main.casefold()
        for phrase in CONTACT_BANNED:
            if phrase.casefold() in lowered:
                failures.append("unapproved claim present: %r" % phrase)
        checks.append(("contact " + route, failures))

    # Both languages must carry the same prefilled subject.
    subjects = {}
    for route in CONTACT_COPY:
        text, _ = _parse(route)
        match = re.search(
            r"mailto:jparedescolmenarejo@gmail\.com\?subject=([^\"'&\s>]+)",
            text or "")
        subjects[route] = match.group(1) if match else None
    failures = []
    if None in subjects.values() or len(set(subjects.values())) != 1:
        failures.append("subject differs between languages: %r" % subjects)
    checks.append(("contact subject identical in both languages", failures))

    return checks


# Task 7: social cards and Person structured data. Every rebuilt page
# (EN, ES and blog) carries the same 1200x630 card and, since the final
# review, the complete OG/Twitter object. The explicit REDIRECT_STUBS
# list is exempt (controller ruling, Task 7 review): those static
# documents are noindex meta-refresh redirects, not pages of the
# rebuilt site, and check_sharing() verifies each one as such. The
# STANDALONE_PAGES (cs2pov, murdoku) are preserved app pages outside
# the rebuild and keep their own markup, so they are exempt too.
# The Person JSON-LD lives on the home pages only, with the jobTitle
# translated. Home titles are the plan's exact strings (& may render
# as &amp;).
OG_IMAGE_URL = BASE_URL + "/og-image.png"
# The card is English-only: its alt describes the English wording on
# every page, in both languages (final review).
OG_IMAGE_ALT = ("Social card reading 'Jose Paredes — Computer Vision & "
                "ML Engineer' and 'Madrid · Open to opportunities', with "
                "Computer Vision, YOLO, PyTorch, FastAPI, React and "
                "Docker chips above jparedesds.com")
SHARING_ROUTES = [r for r in ROUTES
                  if r.endswith("/") and r not in REDIRECT_STUBS
                  and r not in STANDALONE_PAGES]
HOME_TITLES = {
    "/": "Jose Paredes — Ingeniero de visión artificial y machine learning (Madrid)",
    "/en/": "Jose Paredes — Computer Vision & ML Engineer (Madrid)",
}
# Expected og:title per non-stub page (final review): the home pages
# share their full <title>, every other page its own .Title.
OG_TITLES = {
    "/": HOME_TITLES["/"],
    "/en/": HOME_TITLES["/en/"],
    "/about/": "Sobre mí",
    "/en/about/": "About",
    "/projects/": "Proyectos",
    "/en/projects/": "Projects",
    "/mods/": "Mods",
    "/en/mods/": "Mods",
    "/contact/": "Contacto",
    "/en/contact/": "Contact",
    "/privacy/": "Privacidad",
    "/en/privacy/": "Privacy",
    "/repositories/": "Repositorios",
    "/en/repositories/": "Repositories",
    "/cv/": "CV",
    "/en/cv/": "CV",
    "/en/blog/": "Blog",
    "/en/blog/search/": "Search",
    "/en/blog/tags/": "Tags",
    "/en/blog/tags/hls/": "Hls",
    "/en/blog/archives/": "Archive",
    "/en/blog/faq/": "FAQ",
    # Bilingual articles: the Spanish title (see BLOG_POSTS).
    **{route: BLOG_POSTS[route] for route in PUBLISHED_POSTS},
}
ARTICLE_ROUTES = set(PUBLISHED_POSTS)
PERSON_JOBTITLES = {
    "/": "Ingeniero de visión artificial y machine learning",
    "/en/": "Computer Vision & ML Engineer",
}
PERSON_KNOWSABOUT = ("Computer Vision", "YOLO", "PyTorch", "FastAPI",
                     "React", "Docker")
PERSON_ALUMNI = ("The Bridge", "Padre Piquer")
# Approved-facts-only: the JSON-LD must carry exactly these top-level
# keys and exactly the approved collections — no extra facts (Task 7
# review).
PERSON_KEYS = {"@context", "@type", "name", "jobTitle", "url", "image",
               "address", "sameAs", "knowsAbout", "alumniOf"}
PERSON_ADDRESS_KEYS = {"@type", "addressLocality", "addressCountry"}


def _meta_values(text, key, name):
    """Content values of every <meta> whose `key` attribute equals name."""
    values = []
    for tag in re.findall(r"<meta\b[^>]*>", text):
        if _attr(tag, key) == name:
            values.append(_attr(tag, "content") or "")
    return values


def _jsonld_scripts(text):
    """Contents of every <script type=application/ld+json> block."""
    return re.findall(
        r"<script\b[^>]*\btype=(?:\"application/ld\+json\""
        r"|application/ld\+json(?=[\s>]))[^>]*>([\s\S]*?)</script>",
        text)


def _jsonld_type(script):
    """The @type of one ld+json block, or None if it is not a JSON object."""
    try:
        data = json.loads(script)
    except json.JSONDecodeError:
        return None
    return data.get("@type") if isinstance(data, dict) else None


def check_sharing():
    """Task 7 social-card / JSON-LD assertions: (label, failures) pairs."""
    checks = []

    # The exemption is only legitimate while each listed stub really is
    # a noindex meta-refresh redirect (controller ruling, Task 7 review).
    for route in sorted(REDIRECT_STUBS):
        failures = []
        text, _ = _parse(route)
        if text is None:
            failures.append("missing page")
        else:
            refresh = _RefreshParser()
            refresh.feed(text)
            refresh.close()
            if not refresh.has_refresh or not refresh.targets:
                failures.append("no valid meta-refresh redirect")
            else:
                want_target = REFRESH_TARGETS.get(route)
                if want_target is not None and not any(
                        _norm(t) == _norm(want_target)
                        for t in refresh.targets):
                    failures.append("refresh targets %r, want %r"
                                    % (refresh.targets, want_target))
            robots = _meta_values(text, "name", "robots")
            if route != "/es/" and not any("noindex" in value for value in robots):
                failures.append("no noindex robots meta")
        checks.append(("redirect stub " + route, failures))

    for route in SHARING_ROUTES:
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("sharing " + route, ["missing page"]))
            continue

        # One absolute og:image pointing at a file that ships, plus the
        # alt text and the fixed dimensions.
        for prop, want in (("og:image", OG_IMAGE_URL),
                           ("og:image:width", "1200"),
                           ("og:image:height", "630")):
            values = _meta_values(text, "property", prop)
            if len(values) != 1:
                failures.append("%s appears %d times, want 1"
                                % (prop, len(values)))
            elif values[0] != want:
                failures.append("%s is %r, want %r" % (prop, values[0], want))
        alts = _meta_values(text, "property", "og:image:alt")
        if len(alts) != 1 or not alts[0].strip():
            failures.append("og:image:alt missing, empty or duplicated")
        elif unescape(alts[0]) != OG_IMAGE_ALT:
            failures.append("og:image:alt is %r, want the English card "
                            "description %r" % (alts[0], OG_IMAGE_ALT))
        images = _meta_values(text, "name", "twitter:image")
        if len(images) != 1 or images[0] != OG_IMAGE_URL:
            failures.append("twitter:image is %r, want one %s"
                            % (images, OG_IMAGE_URL))
        cards = _meta_values(text, "name", "twitter:card")
        if len(cards) != 1 or cards[0] != "summary_large_image":
            failures.append("twitter:card is %r, want one summary_large_image"
                            % cards)

        # No og:*/article:*/twitter:* meta may appear twice on a page.
        seen = {}
        for tag in re.findall(r"<meta\b[^>]*>", text):
            for key in ("property", "name"):
                value = _attr(tag, key) or ""
                if value.startswith(("og:", "article:", "twitter:")):
                    seen[value] = seen.get(value, 0) + 1
        for name, count in sorted(seen.items()):
            if count > 1:
                failures.append("duplicate meta %s (x%d)" % (name, count))

        # The complete OG/Twitter object, exactly once per tag (final
        # review): type, site_name, title, description, url, locale and
        # the twitter mirrors — not just the image tags.
        is_article = route in ARTICLE_ROUTES
        want_type = "article" if is_article else "website"
        want_locale = "en_US" if route.startswith("/en/") else "es_ES"
        if is_article:
            want_locale = "es_ES"  # bilingual article, Spanish first
        for prop, want in (("og:type", want_type),
                           ("og:site_name", "Jose Paredes"),
                           ("og:title", OG_TITLES[route]),
                           ("og:url", BASE_URL + route),
                           ("og:locale", want_locale)):
            values = _meta_values(text, "property", prop)
            if len(values) != 1:
                failures.append("%s appears %d times, want 1"
                                % (prop, len(values)))
            elif unescape(values[0]) != want:
                failures.append("%s is %r, want %r"
                                % (prop, values[0], want))

        # og:description mirrors the page's own meta description (the
        # localized sitedescription where the page has none); the
        # twitter tags mirror their og counterparts.
        descriptions = _meta_values(text, "name", "description")
        og_desc = _meta_values(text, "property", "og:description")
        if len(descriptions) != 1 or not descriptions[0].strip():
            failures.append("meta description missing, empty or "
                            "duplicated")
        if len(og_desc) != 1:
            failures.append("og:description appears %d times, want 1"
                            % len(og_desc))
        elif descriptions and unescape(og_desc[0]) != unescape(descriptions[0]):
            failures.append("og:description %r differs from meta "
                            "description %r" % (og_desc[0], descriptions[0]))
        tw_titles = _meta_values(text, "name", "twitter:title")
        if len(tw_titles) != 1 or unescape(tw_titles[0]) != OG_TITLES[route]:
            failures.append("twitter:title is %r, want one %r"
                            % (tw_titles, OG_TITLES[route]))
        tw_descs = _meta_values(text, "name", "twitter:description")
        if len(tw_descs) != 1 or (og_desc and unescape(tw_descs[0])
                                  != unescape(og_desc[0])):
            failures.append("twitter:description is %r, want one copy of "
                            "og:description" % tw_descs)

        # Article-only tags: published_time and the ES alternate stay
        # on the article and appear nowhere else.
        published = _meta_values(text, "property", "article:published_time")
        alternates = _meta_values(text, "property", "og:locale:alternate")
        if is_article:
            if len(published) != 1 or not published[0].strip():
                failures.append("article:published_time missing, empty "
                                "or duplicated")
            if len(alternates) != 1 or alternates[0] != "en_US":
                failures.append("og:locale:alternate is %r, want one "
                                "en_US" % alternates)
        else:
            if published:
                failures.append("article:published_time off an article")
            if alternates:
                failures.append("og:locale:alternate off an article")

        # Person JSON-LD belongs to the home pages only; articles carry
        # their own BlogPosting (checked in check_seo). Nothing else has
        # structured data.
        if (route not in HOME_TITLES and route not in ARTICLE_ROUTES
                and _jsonld_scripts(text)):
            failures.append("JSON-LD present off the home page and articles")
        checks.append(("sharing " + route, failures))

    # The card assets ship: SVG source at 1200x630 in the Nightfall
    # palette, PNG rendered from it at the same size.
    failures = []
    svg_path = ROOT / "dist" / "og-image.svg"
    png_path = ROOT / "dist" / "og-image.png"
    if not svg_path.is_file():
        failures.append("dist/og-image.svg missing")
    else:
        svg = svg_path.read_text(encoding="utf-8")
        if 'width="1200"' not in svg or 'height="630"' not in svg:
            failures.append("og-image.svg is not 1200x630")
        for color in ("#292a2d", "#f8f8ff", "#80aadd"):
            if color not in svg:
                failures.append("og-image.svg lacks palette color " + color)
    if not png_path.is_file():
        failures.append("dist/og-image.png missing")
    else:
        data = png_path.read_bytes()
        size = (int.from_bytes(data[16:20], "big"),
                int.from_bytes(data[20:24], "big"))
        if data[:8] != b"\x89PNG\r\n\x1a\n" or size != (1200, 630):
            failures.append("og-image.png is not a 1200x630 PNG (got %r)"
                            % (size,))
    checks.append(("og card assets shipped 1200x630", failures))

    # Home titles, verbatim (entities decoded, whitespace trimmed).
    for route, want in HOME_TITLES.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            failures.append("missing page")
        else:
            match = re.search(r"<title>([\s\S]*?)</title>", text)
            got = unescape(match.group(1)).strip() if match else None
            if got != want:
                failures.append("title is %r, want %r" % (got, want))
        checks.append(("home title " + route, failures))

    # Person JSON-LD on both home pages: valid JSON, one Person script,
    # the plan's facts only. The root home also carries the WebSite
    # script (SEO, checked in check_seo) and nothing else.
    for route, job_title in PERSON_JOBTITLES.items():
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("person jsonld " + route, ["missing page"]))
            continue
        scripts = _jsonld_scripts(text)
        types = [_jsonld_type(script) for script in scripts]
        want_types = ["Person", "WebSite"] if route == "/" else ["Person"]
        if sorted(types, key=str) != want_types:
            failures.append("ld+json types are %r, want %r"
                            % (types, want_types))
        persons = [s for s, t in zip(scripts, types) if t == "Person"]
        if len(persons) != 1:
            failures.append("expected 1 Person ld+json script, found %d"
                            % len(persons))
        else:
            try:
                data = json.loads(persons[0])
            except json.JSONDecodeError as exc:
                failures.append("invalid JSON: %s" % exc)
                data = {}
            if not isinstance(data, dict):
                failures.append("JSON-LD is %s, want an object"
                                % type(data).__name__)
                data = {}
            if set(data) != PERSON_KEYS:
                failures.append("top-level keys are %r, want exactly %r"
                                % (sorted(data), sorted(PERSON_KEYS)))
            if data.get("@context") != "https://schema.org":
                failures.append("@context is %r" % data.get("@context"))
            if data.get("@type") != "Person":
                failures.append("@type is %r, want Person" % data.get("@type"))
            if data.get("name") != "Jose Paredes":
                failures.append("name is %r" % data.get("name"))
            if data.get("jobTitle") != job_title:
                failures.append("jobTitle is %r, want %r"
                                % (data.get("jobTitle"), job_title))
            address = data.get("address")
            if not isinstance(address, dict):
                failures.append("address is %r, want an object" % address)
            else:
                if set(address) != PERSON_ADDRESS_KEYS:
                    failures.append("address keys are %r, want exactly %r"
                                    % (sorted(address),
                                       sorted(PERSON_ADDRESS_KEYS)))
                if (address.get("addressLocality") != "Madrid"
                        or address.get("addressCountry") != "ES"):
                    failures.append("address is %r, want Madrid/ES" % address)
            if data.get("url") != BASE_URL + route:
                failures.append("url is %r, want %s"
                                % (data.get("url"), BASE_URL + route))
            if data.get("image") != OG_IMAGE_URL:
                failures.append("image is %r, want %s"
                                % (data.get("image"), OG_IMAGE_URL))
            # Exact collection comparison: extras and duplicates fail.
            for key, approved in (("sameAs", CONTACT_NETWORKS),
                                  ("knowsAbout", PERSON_KNOWSABOUT)):
                values = data.get(key)
                if (not isinstance(values, list)
                        or not all(isinstance(v, str) for v in values)
                        or sorted(values) != sorted(approved)):
                    failures.append("%s is %r, want exactly %r"
                                    % (key, values, list(approved)))
            alumni = data.get("alumniOf")
            names = ([a.get("name") for a in alumni
                      if isinstance(a, dict)]
                     if isinstance(alumni, list) else None)
            if (names is None or len(alumni) != len(PERSON_ALUMNI)
                    or not all(isinstance(n, str) for n in names)
                    or sorted(names) != sorted(PERSON_ALUMNI)):
                failures.append("alumniOf is %r, want exactly %r"
                                % (alumni, list(PERSON_ALUMNI)))
            elif any(a.get("@type") != "EducationalOrganization"
                     or set(a) != {"@type", "name"} for a in alumni):
                failures.append("alumniOf entries must be "
                                "{@type: EducationalOrganization, name}")
        checks.append(("person jsonld " + route, failures))

    return checks


# SEO (2026-11-30 audit). Thin listings (search, archive, the tag index
# and every tag page) are noindex and out of the sitemap; every other
# rebuilt page is indexable, listed in the sitemap and carries its own
# meta description. Articles carry BlogPosting JSON-LD and no hreflang
# (both languages share one canonical URL); the root home carries the
# WebSite JSON-LD. Post images are sized, lazy and served as WebP, and
# every web font sets font-display.
NOINDEX_ROUTES = {"/en/blog/search/", "/en/blog/tags/",
                  "/en/blog/tags/hls/", "/en/blog/archives/"}
INDEXED_ROUTES = [r for r in SHARING_ROUTES if r not in NOINDEX_ROUTES]
# BlogPosting image per article (front matter `images`); articles left
# out fall back to the social card.
ARTICLE_IMAGES = {
    "/en/blog/2026/11/09/how-subany-video-works/": "/images/case-subany.png",
    "/en/blog/2026/11/23/welding-defects-detection/":
        "/images/welding-pred.jpg",
    "/en/blog/2026/11/25/fluorescent-penetrant-inspection/":
        "/images/penetrant-val-labels.jpg",
    "/en/blog/2026/11/29/cs2-weapon-detection/": "/images/cs2-weapons-pred.jpg",
    "/en/blog/2026/12/04/cleanyourphone-reversible-debloat/":
        "/images/cleanyourphone-app-review.png",
    "/en/blog/2026/12/27/lol-minimap-tracking/": "/images/lol-minimap-pred.jpg",
    "/en/blog/2026/12/30/propovcs2-lab/": "/images/propovcs2-lab-night.png",
    "/en/blog/2026/12/30/he-tennis/": "/images/he-tennis.jpg",
    "/en/blog/2026/12/30/he-tennis-cs2/": "/images/he-tennis-cs2.jpg",
    "/en/blog/2026/12/30/scoutzknivez-gravity-v2/":
        "/images/scoutzknivez-gravity-v2.jpg",
}


def _sitemap_locs():
    """Every <loc> of the per-language sitemaps, as site routes."""
    locs = set()
    for lang in ("es", "en"):
        path = ROOT / "dist" / lang / "sitemap.xml"
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            locs.update(_norm(loc) for loc in
                        re.findall(r"<loc>([^<]+)</loc>", text))
    return locs


def _noindex(text):
    return any("noindex" in value
               for value in _meta_values(text, "name", "robots"))


def _check_blogposting(route, text):
    """Failures for an article's BlogPosting JSON-LD and hreflang."""
    failures = []
    scripts = _jsonld_scripts(text)
    if len(scripts) != 1:
        return ["expected 1 ld+json script, found %d" % len(scripts)]
    try:
        data = json.loads(scripts[0])
    except json.JSONDecodeError as exc:
        return ["invalid JSON: %s" % exc]
    if not isinstance(data, dict):
        return ["JSON-LD is %s, want an object" % type(data).__name__]
    descriptions = _meta_values(text, "name", "description")
    want_image = BASE_URL + ARTICLE_IMAGES.get(route, "/og-image.png")
    expected = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": OG_TITLES[route],
        "description": unescape(descriptions[0]) if descriptions else None,
        "url": BASE_URL + route,
        "mainEntityOfPage": BASE_URL + route,
        "inLanguage": "es",
        "image": [want_image],
        "author": {"@type": "Person", "name": "Jose Paredes",
                   "url": BASE_URL + "/"},
    }
    for key, want in expected.items():
        if data.get(key) != want:
            failures.append("%s is %r, want %r" % (key, data.get(key), want))
    if not page(want_image[len(BASE_URL):]).is_file():
        failures.append("image %s is not in dist" % want_image)
    day = "-".join(re.search(r"/(\d{4})/(\d{2})/(\d{2})/", route).groups())
    published = str(data.get("datePublished", ""))
    modified = str(data.get("dateModified", ""))
    if not published.startswith(day):
        failures.append("datePublished %r is not the route date %s"
                        % (published, day))
    try:
        from datetime import datetime
        if datetime.fromisoformat(modified) < datetime.fromisoformat(published):
            failures.append("dateModified %r before datePublished %r"
                            % (modified, published))
    except ValueError:
        failures.append("dates are not ISO 8601: %r, %r"
                        % (published, modified))
    if not data.get("keywords"):
        failures.append("keywords missing")
    # One URL for both languages: no hreflang alternates at all (an
    # hreflang to ?lang=en, canonicalised to the bare URL, conflicts).
    for tag in re.findall(r"<link\b[^>]*>", text):
        if _attr(tag, "hreflang"):
            failures.append("hreflang alternate on an article: %s" % tag)
    return failures


def _check_post_images(text):
    """Failures for the content images of one article."""
    failures = []
    match = re.search(r'<div class="?post-content[\s\S]*?</article>', text)
    if match is None:
        return ["no post content"]
    content = match.group(0)
    for tag in re.findall(r"<img\b[^>]*>", content):
        src = _attr(tag, "src") or ""
        for name, want in (("loading", "lazy"), ("decoding", "async")):
            if _attr(tag, name) != want:
                failures.append("%s: %s is %r, want %r"
                                % (src, name, _attr(tag, name), want))
        if not (_attr(tag, "width") or "").isdigit() or \
                not (_attr(tag, "height") or "").isdigit():
            failures.append("%s: no intrinsic width/height" % src)
    pictures = re.findall(r"<picture>([\s\S]*?)</picture>", content)
    local = [src for src in (_attr(tag, "src") or "" for tag in
                             re.findall(r"<img\b[^>]*>", content))
             if src.startswith("/images/") and src.endswith((".jpg", ".png"))]
    if len(pictures) != len(local):
        failures.append("%d local JPEG/PNG images but %d <picture> blocks"
                        % (len(local), len(pictures)))
    for block in pictures:
        source = re.search(r"<source\b[^>]*>", block)
        img = re.search(r"<img\b[^>]*>", block)
        if source is None or img is None:
            failures.append("<picture> without <source> or <img>")
            continue
        original = page(_attr(img.group(0), "src") or "")
        if _attr(source.group(0), "type") != "image/webp":
            failures.append("%s: <source> is not image/webp" % original.name)
        for candidate in (_attr(source.group(0), "srcset") or "").split(","):
            url = candidate.strip().split(" ")[0]
            webp = page(url)
            if not url.endswith(".webp") or not webp.is_file():
                failures.append("WebP candidate %r missing" % url)
            elif (original.is_file()
                    and webp.stat().st_size >= original.stat().st_size):
                failures.append("%s is not smaller than %s"
                                % (webp.name, original.name))
    return failures


def check_seo():
    """SEO audit assertions: (label, failures) pairs."""
    checks = []

    # robots.txt allows everything and points at the sitemap index,
    # which lists both language sitemaps.
    failures = []
    robots = ROOT / "dist" / "robots.txt"
    text = robots.read_text(encoding="utf-8") if robots.is_file() else ""
    if "Allow: /" not in text:
        failures.append("robots.txt does not allow /")
    if "Sitemap: %s/sitemap.xml" % BASE_URL not in text:
        failures.append("robots.txt does not point at the sitemap index")
    index = page("/sitemap.xml")
    index_text = index.read_text(encoding="utf-8") if index.is_file() else ""
    for lang in ("es", "en"):
        if "%s/%s/sitemap.xml" % (BASE_URL, lang) not in index_text:
            failures.append("sitemap index lacks the %s sitemap" % lang)
    checks.append(("robots.txt and sitemap index", failures))

    locs = _sitemap_locs()
    for route in INDEXED_ROUTES:
        failures = []
        text, _ = _parse(route)
        if text is None:
            failures.append("missing page")
        else:
            if _noindex(text):
                failures.append("noindex on an indexable page")
            if route not in locs:
                failures.append("not in the sitemap")
        checks.append(("indexable " + route, failures))

    tag_pages = sorted((ROOT / "dist" / "en" / "blog" / "tags")
                       .glob("*/index.html"))
    for route in sorted(NOINDEX_ROUTES):
        failures = []
        text, _ = _parse(route)
        if text is None:
            failures.append("missing page")
        elif not _noindex(text):
            failures.append("no noindex robots meta")
        if route in locs:
            failures.append("listed in the sitemap")
        checks.append(("noindex " + route, failures))
    failures = []
    if not tag_pages:
        failures.append("no tag pages built")
    for path in tag_pages:
        if not _noindex(path.read_text(encoding="utf-8")):
            failures.append("%s lacks noindex" % path.parent.name)
    failures += ["%s listed in the sitemap" % loc for loc in sorted(locs)
                 if loc.startswith("/en/blog/tags/")]
    checks.append(("noindex on every tag page (%d)" % len(tag_pages),
                   failures))

    # Own descriptions, verbatim, and no two indexable pages share one.
    seen = {}
    for route in INDEXED_ROUTES:
        text, _ = _parse(route)
        if text is None:
            continue
        values = _meta_values(text, "name", "description")
        if len(values) == 1:
            seen.setdefault(unescape(values[0]), []).append(route)
        want = PAGE_DESCRIPTIONS.get(route)
        if want is not None:
            failures = []
            if len(values) != 1 or unescape(values[0]) != want:
                failures.append("meta description is %r, want %r"
                                % (values, want))
            checks.append(("own description " + route, failures))
    checks.append(("meta descriptions unique",
                   ["%r shared by %s" % (value[:50], ", ".join(routes))
                    for value, routes in seen.items() if len(routes) > 1]))

    # Articles: BlogPosting, no hreflang, sized/lazy/WebP images.
    for route in PUBLISHED_POSTS:
        text, _ = _parse(route)
        if text is None:
            checks.append(("blogposting " + route, ["missing page"]))
            continue
        checks.append(("blogposting " + route,
                       _check_blogposting(route, text)))
        checks.append(("post images " + route, _check_post_images(text)))

    # WebSite JSON-LD on the root home (site name in search results).
    failures = []
    text, _ = _parse("/")
    sites = [json.loads(s) for s in _jsonld_scripts(text or "")
             if _jsonld_type(s) == "WebSite"]
    if len(sites) != 1:
        failures.append("expected 1 WebSite ld+json, found %d" % len(sites))
    else:
        for key, want in (("name", "Jose Paredes"), ("url", BASE_URL + "/"),
                          ("alternateName", ["jparedesDS",
                                             "jparedesds.com"])):
            if sites[0].get(key) != want:
                failures.append("%s is %r, want %r"
                                % (key, sites[0].get(key), want))
    checks.append(("website jsonld /", failures))

    # Every @font-face of the shipped stylesheets sets font-display.
    failures = []
    faces = 0
    for path in sorted((ROOT / "dist" / "css").glob("*.css")):
        for face in re.findall(r"@font-face\s*\{[^}]*\}",
                               path.read_text(encoding="utf-8")):
            faces += 1
            if "font-display" not in face:
                failures.append("%s: @font-face without font-display"
                                % path.name)
    if not faces:
        failures.append("no @font-face found")
    checks.append(("font-display on every @font-face (%d)" % faces,
                   failures))

    return checks


# Task 8: the bilingual 404. GitHub Pages serves only /404.html, so the
# build must ship exactly one 404 document, built from the default
# language, showing both languages and the approved links. The copy is
# the plan's wording and is asserted verbatim.
NF_TITLE = {"en": "Not found", "es": "No encontrado"}
NF_TEXT = {
    "en": ("The page you are looking for does not exist or has moved. "
           "Use the links below to get back on track."),
    "es": ("La página que buscas no existe o se ha movido. "
           "Usa los enlaces de abajo para continuar explorando el sitio."),
}
# href -> the visible label the link must carry.
NF_LINKS = {
    "/": "Volver al inicio",
    "/projects/": "Proyectos",
    "/contact/": "Contacto",
    "/en/": "Back to the home page",
    "/en/projects/": "Projects",
    "/en/contact/": "Contact",
    "/en/blog/": "Blog",
}


def _headings(html):
    """(level, attrs, inner html) of every heading in an HTML fragment."""
    return re.findall(r"<h([1-6])([^>]*)>([\s\S]*?)</h\1>", html)


def _dist_target(path):
    """The built file a site-absolute path points at."""
    target = ROOT / "dist" / path.lstrip("/")
    return target / "index.html" if path.endswith("/") else target


def check_404():
    """Task 8 bilingual 404 assertions: (label, failures) pairs."""
    checks = []

    # Exactly one 404 document ships, and it is the root one GitHub
    # Pages serves.
    failures = []
    found = sorted(p.relative_to(ROOT).as_posix()
                   for p in (ROOT / "dist").rglob("404.html"))
    if found != ["dist/404.html"]:
        failures.append("404 outputs are %r, want exactly ['dist/404.html']"
                        % (found,))
    checks.append(("single 404 output", failures))

    # GitHub Pages does not serve /es/404.html, so it must not exist.
    failures = []
    if (ROOT / "dist" / "es" / "404.html").is_file():
        failures.append("dist/es/404.html exists")
    checks.append(("no /es/404.html", failures))

    text, parser = _parse("/404.html")
    if text is None:
        checks.append(("bilingual 404", ["missing dist/404.html"]))
        return checks

    main = _main_html(text)
    if main is None:
        checks.append(("bilingual 404", ["no <main> region"]))
        return checks

    # Both languages are visible: a title and a short explanation each.
    failures = []
    visible = _visible_text(main)
    for lang in ("en", "es"):
        if NF_TITLE[lang] not in visible:
            failures.append("missing %s title %r" % (lang, NF_TITLE[lang]))
        if NF_TEXT[lang] not in visible:
            failures.append("missing %s text %r" % (lang, NF_TEXT[lang]))
    checks.append(("bilingual 404 copy", failures))

    # A real heading per language; the Spanish block is marked lang="es".
    failures = []
    heads = _headings(main)
    h1s = [head for head in heads if head[0] == "1"]
    if len(h1s) != 1:
        failures.append("expected 1 h1, found %d" % len(h1s))
    elif NF_TITLE["en"] not in _visible_text(h1s[0][2]):
        failures.append("the h1 is not the English title %r"
                        % NF_TITLE["en"])
    # The Spanish block is a section marked lang="es" (so its paragraph
    # and links are announced in Spanish too) with its own heading.
    es_blocks = re.findall(
        r"<section\b[^>]*\blang=(?:\"es\"|es)[^>]*>([\s\S]*?)</section>",
        main)
    if len(es_blocks) != 1:
        failures.append("expected 1 section marked lang=es, found %d"
                        % len(es_blocks))
    else:
        es_heads = _headings(es_blocks[0])
        if len(es_heads) != 1:
            failures.append("expected 1 heading in the lang=es block, "
                            "found %d" % len(es_heads))
        elif NF_TITLE["es"] not in _visible_text(es_heads[0][2]):
            failures.append("the lang=es heading is not the Spanish title %r"
                            % NF_TITLE["es"])
    checks.append(("404 headings", failures))

    # The two language blocks are separated by a horizontal rule.
    failures = []
    rule = main.find("<hr")
    en_pos = main.find(NF_TITLE["en"])
    es_pos = main.find(NF_TITLE["es"])
    if rule == -1:
        failures.append("no <hr> between the two language blocks")
    elif not (en_pos < rule < es_pos):
        failures.append("the rule does not separate the blocks "
                        "(en@%d rule@%d es@%d)" % (en_pos, rule, es_pos))
    checks.append(("404 rule", failures))

    # The approved links, each with visible text.
    failures = []
    body = _LangParser()
    body.feed(main)
    body.close()
    anchors = [(href, label) for href, label in body.anchors]
    for href, label in NF_LINKS.items():
        matching = [(h, l) for h, l in anchors if _norm(h) == href]
        if not matching:
            failures.append("no link to %s" % href)
        elif not any(l.strip() for _, l in matching):
            failures.append("the link to %s has no text" % href)
        elif not any(l.strip() == label for _, l in matching):
            failures.append("the link to %s is labelled %r, want %r"
                            % (href, matching[0][1].strip(), label))
    checks.append(("404 links", failures))

    # The page works without JavaScript: no script and no inline
    # handlers in the content.
    failures = []
    if re.search(r"<script\b", main, re.IGNORECASE):
        failures.append("the 404 content contains a <script>")
    if re.search(r"<[^>]+\son[a-z]+\s*=", main, re.IGNORECASE):
        failures.append("the 404 content contains an inline event handler")
    checks.append(("404 without JS", failures))

    # No meta refresh: the page must not redirect anywhere.
    failures = []
    refresh = _RefreshParser()
    refresh.feed(text)
    refresh.close()
    if refresh.has_refresh:
        failures.append("the 404 page uses a meta refresh")
    checks.append(("404 without meta refresh", failures))

    # The dark shell of the site survives: header, footer, stylesheet.
    failures = []
    if "<header" not in text:
        failures.append("no <header> (site shell lost)")
    if "<footer" not in text:
        failures.append("no <footer> (site shell lost)")
    if not re.search(r"<link[^>]*rel=stylesheet[^>]*>", text):
        failures.append("no stylesheet link (dark shell lost)")
    checks.append(("404 keeps the site shell", failures))

    # Every site-absolute link on the page resolves in the build.
    failures = []
    targets = [href for href, _ in parser.anchors]
    targets += [href for _, href in parser.alternates]
    targets.append(parser.canonical or "")
    for href in targets:
        path = _norm(href)
        if not path.startswith("/"):
            continue
        path = path.split("#")[0].split("?")[0]
        if not path:
            continue
        if not _dist_target(path).exists():
            failures.append("dangling link to %s" % path)
    checks.append(("404 links resolve", failures))

    return checks


# Task 9: the accessible mobile menu. The shared header replaces the
# checkbox/label hack with a real <button aria-expanded aria-controls>
# plus a small inline JS (Escape closes and refocuses the button, true
# outside clicks close, the closed panel is inert on mobile). Every page
# that carries the site header must ship the new markup; the redirect
# stubs have no header and are exempt.
MENU_ROUTES = [r for r in ROUTES
               if r.endswith("/") and r not in REDIRECT_STUBS
               and r not in STANDALONE_PAGES]
MENU_ROUTES += ["/404.html"]
MENU_LABELS = {"en": "Menu", "es": "Menú"}


def _brace_body(text, open_pos):
    """Content between the brace at open_pos and its matching close.

    The menu script and the menu CSS contain no braces inside string
    literals, so depth counting is exact for them.
    """
    if open_pos < 0 or open_pos >= len(text) or text[open_pos] != "{":
        return None
    depth = 0
    for i in range(open_pos, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[open_pos + 1:i]
    return None


def _fn_body(text, anchor):
    """Brace-matched body of the first function at/after `anchor`."""
    pos = text.find(anchor)
    if pos == -1:
        return None
    fpos = text.find("function", pos)
    if fpos == -1:
        return None
    return _brace_body(text, text.find("{", fpos))


def _menu_script_failures(text):
    """Code-path assertions on the inline menu script.

    The build is minified (identifiers renamed, single quotes turned to
    double), so the assertions are structural: they locate the function
    bodies by brace matching instead of by name. A substring search for
    "Escape" alone would pass even with the focus restore or the state
    sync removed; these checks fail in that case.
    """
    failures = []
    scripts = [s for s in re.findall(r"<script>([\s\S]*?)</script>", text)
               if "menuToggle" in s]
    if len(scripts) != 1:
        return ["expected 1 inline menu script, found %d" % len(scripts)]
    script = scripts[0].replace("'", '"')

    # data-open and aria-expanded are set together in the state function.
    pos = script.find('"data-open"')
    fpos = script.rfind("function", 0, pos) if pos != -1 else -1
    body = _brace_body(script, script.find("{", fpos)) if fpos != -1 else None
    if body is None or "setAttribute" not in body or '"aria-expanded"' not in body:
        failures.append("state function does not set both data-open "
                        "and aria-expanded")

    # A keydown listener handles Escape and refocuses the button on close.
    body = _fn_body(script, 'addEventListener("keydown"')
    if body is None:
        failures.append("no keydown listener registered")
    else:
        if '"Escape"' not in body:
            failures.append("keydown listener does not handle Escape")
        if ".focus()" not in body:
            failures.append("Escape close does not refocus the button")

    # A document click listener closes on true outside clicks only: its
    # body must exempt both the button and the panel via contains().
    if 'document.addEventListener("click"' not in script:
        failures.append("no document click listener registered")
    else:
        body = _fn_body(script, 'document.addEventListener("click"')
        if body is None or body.count(".contains(") < 2:
            failures.append("outside-click handler must exempt the button "
                            "and the panel")
    return failures


def check_menu():
    """Task 9 mobile-menu assertions: (label, failures) pairs."""
    checks = []

    for route in MENU_ROUTES:
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("menu " + route, ["missing page"]))
            continue

        # The legacy checkbox/label markup must be gone (quoted and
        # minified-bare forms alike).
        for needle in ('class="side-menu"', "class=side-menu",
                       '<label class="hamb"', "<label class=hamb"):
            if needle in text:
                failures.append("legacy markup present: %s" % needle)

        # Exactly one toggle button with the required attributes.
        toggles = [t for t in re.findall(r"<button\b[^>]*>", text)
                   if _attr(t, "class") == "menuToggle"]
        if len(toggles) != 1:
            failures.append("expected 1 button.menuToggle, found %d"
                            % len(toggles))
        else:
            tag = toggles[0]
            for name, want in (("type", "button"),
                               ("aria-expanded", "false"),
                               ("aria-controls", "site-menu")):
                if _attr(tag, name) != want:
                    failures.append("menuToggle %s is %r, want %r"
                                    % (name, _attr(tag, name), want))
            want_label = MENU_LABELS["en" if route.startswith("/en/")
                                     else "es"]
            if _attr(tag, "aria-label") != want_label:
                failures.append("menuToggle aria-label is %r, want %r"
                                % (_attr(tag, "aria-label"), want_label))
            body = re.search(
                r"<button\b[^>]*\bclass=(?:\"menuToggle\""
                r"|menuToggle(?=[\s>]))[^>]*>([\s\S]*?)</button>", text)
            if body is None or "hamb-line" not in body.group(1):
                failures.append("menuToggle lacks the hamb-line icon span")

        # The panel is a labelled nav the button can control.
        navs = [t for t in re.findall(r"<nav\b[^>]*>", text)
                if _attr(t, "id") == "site-menu"]
        if len(navs) != 1:
            failures.append("expected 1 nav#site-menu, found %d" % len(navs))
        elif _attr(navs[0], "class") != "headerLinks":
            failures.append("nav#site-menu class is %r, want headerLinks"
                            % _attr(navs[0], "class"))

        # The inline script's actual code paths (state sync, Escape +
        # focus restore, outside-click listener), not just substrings.
        failures += _menu_script_failures(text)
        checks.append(("menu " + route, failures))

    # The panel/button CSS ships in the shared custom-head style block.
    # The declarations must sit in the right rules: display:block inside
    # the 768px media query (a desktop regression otherwise) and
    # max-height:100% inside the [data-open] panel rule. The minifier
    # drops quotes around simple attribute values and spaces in preludes.
    failures = []
    text, _ = _parse("/")
    if text is None:
        failures.append("missing page")
    else:
        css = _site_css()
        if ".menuToggle:focus-visible" not in css:
            failures.append("no .menuToggle:focus-visible rule")
        if "outline:2px solid #80aadd" not in css:
            failures.append("no 2px #80aadd focus outline")
        if not re.search(r"\.menuToggle\{[^}]*display:none", css):
            failures.append("menuToggle is not hidden by default (desktop)")
        shown_in_query = False
        for m in re.finditer(r"@media[^{]*\{", css):
            if "max-width:768px" not in re.sub(r"\s+", "", m.group(0)):
                continue
            body = _brace_body(css, m.end() - 1)
            if body and ".menuToggle{display:block" in re.sub(r"\s+", "", body):
                shown_in_query = True
        if not shown_in_query:
            failures.append("menuToggle display:block is not inside the "
                            "max-width:768px media query")
        rule = re.search(r'\[data-open=(?:"true"|true)\]\s*\.headerLinks\s*\{',
                         css)
        body = _brace_body(css, rule.end() - 1) if rule else None
        if body is None or "max-height:100%" not in re.sub(r"\s+", "", body):
            failures.append("max-height:100% is not inside the "
                            "[data-open=true] .headerLinks rule")
    checks.append(("menu CSS", failures))

    return checks


# Task 10: bilingual privacy pages, linked from the consent banner and
# the footer. The consent script carries a language-aware data-privacy
# attribute (/privacy/ EN, /es/privacy/ ES); the footer keeps the
# existing copyright/built-with line and appends a localized
# Privacy/Privacidad link. The Pulse tracker was retired on 2026-12-30
# (its Worker answers 404): neither its tag nor its disclosure may come
# back. The copy may only use the verified facts: no legal entity, VAT
# number or retention claims.
PRIVACY_PAGES = ("/privacy/", "/en/privacy/")
PRIVACY_LABELS = {"en": "Privacy", "es": "Privacidad"}
PRIVACY_EMAIL = "jparedescolmenarejo@gmail.com"
PRIVACY_GA_ID = "G-Y85VJ3E6W4"
PRIVACY_FACTS = {
    "/en/privacy/": [
        ("Jose Paredes",), ("Madrid",),
        ("Google Analytics",), ("G-Y85VJ3E6W4",), ("_ga",),
        ("consent",),
        ("localStorage",),
        ("ga_consent_v1",),
        (PRIVACY_EMAIL,),
    ],
    "/privacy/": [
        ("Jose Paredes",), ("Madrid",),
        ("Google Analytics",), ("G-Y85VJ3E6W4",), ("_ga",),
        ("consentimiento",),
        ("localStorage",),
        ("ga_consent_v1",),
        (PRIVACY_EMAIL,),
    ],
}
PRIVACY_STUB_WORDS = ("placeholder", "being written", "provisional",
                      "en redacción")
PRIVACY_BANNED = (r"\bVAT\b", r"\bCIF\b", r"\bNIF\b", r"\bS\.L\.",
                  r"\bLtd\b", r"\bInc\b", r"\bretention\b",
                  r"\bretención\b")
# Task 10 review: the required disclosures are asserted as whole
# polarity-sensitive phrases on the normalized visible text, not as
# bare keywords — deleting "If you decline, it never loads", dropping
# the revocation steps must fail. "banned" lists the reversed polarities explicitly.
PRIVACY_DISCLOSURES = {
    "/en/privacy/": {
        "required": [
            "only after you accept",
            "if you decline, it never loads",
            "the legal basis is your consent",
            "to understand how the site is used",
            "delete the cookies and site data",
            "reload the page",
            "the banner will appear again",
            "declining keeps google analytics off",
        ],
        "banned": [
            "pulse",
            "loads before you accept",
            "without your consent",
        ],
        # Unverified operational promises trimmed by the Task 10 review
        # ruling; they must not return.
        "unverified": [
            "i do not combine it with any other data source",
            "no server-side record of your choice",
            "no advertising networks run on this site",
            "i only use your message to reply",
        ],
    },
    "/privacy/": {
        "required": [
            "solo después de que aceptes",
            "si lo rechazas, no se carga nunca",
            "la base legal es tu consentimiento",
            "para saber cómo se usa",
            "elimina las cookies y los datos de sitio",
            "recarga la página",
            "el banner volverá a aparecer",
            "rechazar mantiene google analytics desactivado",
        ],
        "banned": [
            "pulse",
            "se carga antes de que aceptes",
            "sin tu consentimiento",
        ],
        # Promesas operativas no verificadas, retiradas por la revisión
        # de la Task 10; no deben volver.
        "unverified": [
            "no los combino con ninguna otra fuente de datos",
            "no guarda ningún registro de tu elección en un servidor",
            "no hay redes publicitarias en este sitio",
            "solo uso tu mensaje para responderte",
        ],
    },
}
# The consent tag must stay functionally identical (defer, same
# URL/attributes, nothing added): the full ordered attribute list
# is pinned, quoted and minified-bare forms alike.
CONSENT_SRC = "/consent.js?v=4"


def _norm_text(html):
    """Visible text of a fragment, whitespace collapsed, casefolded."""
    return re.sub(r"\s+", " ", _visible_text(html)).casefold()


_TAG_ATTR_RE = re.compile(
    r"\s([a-zA-Z_:][-a-zA-Z0-9_:.]*)"
    r"(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'>]+)))?")


def _tag_attrs(tag):
    """Ordered (name, value) pairs of a raw start tag.

    Boolean attributes (defer) get None; quoted and minified-bare
    values are unquoted, so the list compares equal across builds.
    """
    body = tag[tag.find(" ") + 1:] if " " in tag else ""
    if body.endswith(">"):
        body = body[:-1]
    attrs = []
    # Pad so the first attribute also has the leading whitespace the
    # tokenizer expects.
    for match in _TAG_ATTR_RE.finditer(" " + body):
        value = match.group(2)
        if value is None:
            value = match.group(3)
        if value is None:
            value = match.group(4)
        attrs.append((match.group(1).lower(), value))
    return attrs


def _script_tags(text):
    """Every raw <script ...> start tag in a built page."""
    return re.findall(r"<script\b[^>]*>", text)


def _footer_html(text):
    """Inner HTML of the site <footer class="footer">, or None.

    Blog pages also carry per-post <footer class="entry-footer"> cards,
    so the class is matched explicitly (quoted and minified-bare).
    """
    match = re.search(
        r'<footer\b[^>]*\bclass=(?:"footer"|footer(?=[\s>]))[^>]*>'
        r"([\s\S]*?)</footer>", text)
    return match.group(1) if match else None


def check_privacy():
    """Task 10 privacy assertions: (label, failures) pairs."""
    checks = []

    # The pages exist and carry the verified facts, not the stub notice.
    for route in PRIVACY_PAGES:
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("privacy page " + route, ["missing page"]))
            continue
        main = _main_html(text) or ""
        for alternatives in PRIVACY_FACTS[route]:
            if not any(alt in main for alt in alternatives):
                failures.append("missing fact: %s"
                                % " / ".join(alternatives))
        visible = _visible_text(main)
        lowered = visible.casefold()
        for word in PRIVACY_STUB_WORDS:
            if word in lowered:
                failures.append("stub wording still present: %r" % word)
        for pattern in PRIVACY_BANNED:
            if re.search(pattern, visible, re.IGNORECASE):
                failures.append("unapproved claim matches %r" % pattern)
        normalized = _norm_text(main)
        for phrase in PRIVACY_DISCLOSURES[route]["required"]:
            if phrase not in normalized:
                failures.append("missing disclosure: %r" % phrase)
        for phrase in PRIVACY_DISCLOSURES[route]["banned"]:
            if phrase in normalized:
                failures.append("banned disclosure present: %r" % phrase)
        for phrase in PRIVACY_DISCLOSURES[route]["unverified"]:
            if phrase in normalized:
                failures.append("unverified promise present: %r" % phrase)
        if not _href_present(main, "mailto:" + PRIVACY_EMAIL):
            failures.append("no mailto link to " + PRIVACY_EMAIL)
        checks.append(("privacy page " + route, failures))

    # The consent script tag stays functionally identical (defer, same
    # src/data-ga) and carries the right data-privacy per language on
    # every page that ships the site shell (the blog is EN).
    for route in MENU_ROUTES:
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("consent data-privacy " + route,
                           ["missing page"]))
            continue
        want = "/en/privacy/" if route.startswith("/en/") else "/privacy/"
        want_attrs = [("defer", None), ("src", CONSENT_SRC),
                      ("data-ga", PRIVACY_GA_ID), ("data-privacy", want)]
        tags = [t for t in _script_tags(text)
                if "/consent.js" in (_attr(t, "src") or "")]
        if len(tags) != 1:
            failures.append("expected 1 consent script tag, found %d"
                            % len(tags))
        else:
            attrs = _tag_attrs(tags[0])
            if attrs != want_attrs:
                failures.append("consent tag attrs are %r, want %r"
                                % (attrs, want_attrs))
        checks.append(("consent data-privacy " + route, failures))

    # The footer keeps the existing line and appends the localized link.
    for route in MENU_ROUTES:
        failures = []
        text, _ = _parse(route)
        if text is None:
            checks.append(("footer privacy " + route, ["missing page"]))
            continue
        footer = _footer_html(text)
        if footer is None:
            checks.append(("footer privacy " + route, ["no <footer>"]))
            continue
        is_en = route.startswith("/en/")
        want = "/en/privacy/" if is_en else "/privacy/"
        label = PRIVACY_LABELS["en" if is_en else "es"]
        built = "Built with" if is_en else "Hecho con"
        for needle in ("2026 Jose Paredes", built):
            if needle not in footer:
                failures.append("existing footer line lost: %r" % needle)
        for href in ("https://gohugo.io",
                     "https://github.com/LordMathis/hugo-theme-nightfall"):
            if not _href_present(footer, href):
                failures.append("built-with link lost: " + href)
        parser = _LangParser()
        parser.feed(footer)
        parser.close()
        links = [(h, l) for h, l in parser.anchors if _norm(h) == want]
        if not links:
            failures.append("no footer link to " + want)
        elif not any(l.strip() == label for _, l in links):
            failures.append("footer privacy link labelled %r, want %r"
                            % (links[0][1].strip(), label))
        checks.append(("footer privacy " + route, failures))

    return checks


# Task 11: the bilingual CV. Two A4 PDFs (two pages max) printed from
# the build-time HTML templates in scripts/cv/ via scripts/cv/print.ps1;
# the templates are sources, not published pages. Only the approved
# facts may appear; tenure phrases and podium places are banned exactly
# as in About. PyMuPDF verifies the shipped PDFs themselves: facts in
# the extracted text, page count, A4 geometry, no embedded images (no
# photos), no text outside the page (clipping) and a readable minimum
# font size.
CV_PDFS = {
    "en": {"static": "static/resume.pdf", "dist": "dist/resume.pdf",
           "template": "scripts/cv/cv-en.html"},
    "es": {"static": "static/resume-es.pdf", "dist": "dist/resume-es.pdf",
           "template": "scripts/cv/cv-es.html"},
}
CV_FACTS = {
    "en": [
        ("Jose Paredes Colmenarejo",),
        ("Computer Vision & ML Engineer",),
        ("Computer Vision",),
        ("Madrid",),
        ("jparedescolmenarejo@gmail.com",),
        ("linkedin.com/in/jparedesDS",),
        ("github.com/jparedesDS",),
        ("jparedesds.com",),
        ("local-first",),
        ("EIPSA",),
        ("Data Analyst & AI Engineer",),
        ("01/2024",), ("Present",),
        ("YOLO11",),
        ("penetrant inspection",),
        ("welding defect",),
        ("DocFlow",),
        ("internal SaaS in production",),
        ("21 API routers",),
        ("24 service layers",),
        ("24 frontend screens",),
        ("FastAPI",), ("React",), ("DocuSign",), ("JWT",),
        ("Docker",), ("Claude",),
        ("DXF",), ("80%",),
        ("ERP",), ("500+",),
        ("Tableau",),
        ("Comunicación Permanente",),
        ("Data Management Technician",),
        ("01/2021",), ("12/2023",),
        ("10,000+",), ("25%",),
        ("Grupo ANOVO",),
        ("Electronics Lab Technician",),
        ("01/2015",), ("12/2020",),
        ("50+",), ("95%",),
        ("Subany",), ("CleanYourMail",), ("CleanYourPhone",),
        ("Pro POV CS2",),
        ("Python",), ("PyTorch",), ("OpenCV",), ("scikit-learn",),
        ("Data Science Bootcamp",), ("The Bridge",),
        ("09/2021",), ("06/2022",),
        ("Advanced Vocational Degree in Telecommunications",),
        ("Padre Piquer",), ("2010",), ("2012",),
        ("Spanish (native)",), ("English (B2)",),
        ("35+",), ("290+",), ("15+",),
        ("Hugging Face",), ("v9",), ("v12",),
        ("Kaggle",),
        ("bronze medal in multilabel image classification",),
        ("ResNet152",),
    ],
    "es": [
        ("Jose Paredes Colmenarejo",),
        ("Ingeniero de visión artificial y machine learning",),
        ("Visión artificial",),
        ("Madrid",),
        ("jparedescolmenarejo@gmail.com",),
        ("linkedin.com/in/jparedesDS",),
        ("github.com/jparedesDS",),
        ("jparedesds.com",),
        ("funcionan en local",),
        ("EIPSA",),
        ("Analista de datos e ingeniero de IA",),
        ("01/2024",), ("actualidad",),
        ("YOLO11",),
        ("líquidos penetrantes",),
        ("defectos de soldadura",),
        ("DocFlow",),
        ("SaaS interno en producción",),
        ("21 routers",),
        ("24 capas de servicio",),
        ("24 pantallas",),
        ("FastAPI",), ("React",), ("DocuSign",), ("JWT",),
        ("Docker",), ("Claude",),
        ("DXF",), ("80%",),
        ("ERP",), ("500+",),
        ("Tableau",),
        ("Comunicación Permanente",),
        ("Técnico de gestión de datos",),
        ("01/2021",), ("12/2023",),
        ("10.000+", "10,000+"), ("25%",),
        ("Grupo ANOVO",),
        ("Técnico de laboratorio de electrónica",),
        ("01/2015",), ("12/2020",),
        ("50+",), ("95%",),
        ("Subany",), ("CleanYourMail",), ("CleanYourPhone",),
        ("Pro POV CS2",),
        ("Python",), ("PyTorch",), ("OpenCV",), ("scikit-learn",),
        ("Bootcamp de Data Science",), ("The Bridge",),
        ("09/2021",), ("06/2022",),
        ("Grado Superior en Telecomunicaciones",),
        ("Padre Piquer",), ("2010",), ("2012",),
        ("Español (nativo)",), ("Inglés (B2)",),
        ("35+",), ("290+",), ("15+",),
        ("Hugging Face",), ("v9",), ("v12",),
        ("Kaggle",),
        ("medalla de bronce en clasificación de imágenes multietiqueta",),
        ("ResNet152",),
    ],
}
# Final review: the CVs may only claim Spanish native + English B2 in
# the Languages section; the "Bilingual"/"Bilingüe" summary overstatement
# is banned alongside the tenure phrases and podium places.
CV_BANNED = ("four years", "4 years", "cuatro años", "4 años",
             "3rd place", "3er puesto", "tercer puesto",
             "bilingual", "bilingüe",
             # The public PDFs carry no phone number (2026-11 review).
             "616 744 808", "+34")


def _pdf_text(doc):
    """All PDF text, whitespace collapsed so line wraps join phrases."""
    return re.sub(r"\s+", " ", " ".join(p.get_text() for p in doc))


def check_cv():
    """Task 11 bilingual CV assertions: (label, failures) pairs."""
    checks = []

    # Build-time templates: A4 print CSS, the print-blue accent, the
    # page language, and no photos.
    for lang, spec in CV_PDFS.items():
        failures = []
        path = ROOT / spec["template"]
        if not path.is_file():
            failures.append("missing template " + spec["template"])
        else:
            html = path.read_text(encoding="utf-8")
            flat = re.sub(r"\s+", " ", html)
            if "size: A4" not in flat:
                failures.append("template lacks @page size: A4")
            if "margin: 14mm" not in flat:
                failures.append("template lacks @page margin: 14mm")
            if "#2f6db3" not in html:
                failures.append("template lacks the print accent #2f6db3")
            if re.search(r"<img\b", html, re.IGNORECASE):
                failures.append("template contains an <img> (no photos)")
            if ('lang="%s"' % lang) not in html:
                failures.append('template html lang is not "%s"' % lang)
        checks.append(("cv template " + lang, failures))

    if fitz is None:
        checks.append(("cv pdfs", ["PyMuPDF (fitz) is not installed"]))
        return checks

    for lang, spec in CV_PDFS.items():
        failures = []
        static = ROOT / spec["static"]
        dist = ROOT / spec["dist"]
        for path in (static, dist):
            if not path.is_file():
                failures.append("missing "
                                + path.relative_to(ROOT).as_posix())
        if failures:
            checks.append(("cv pdf " + lang, failures))
            continue
        if static.read_bytes() != dist.read_bytes():
            failures.append("dist copy differs from the static source "
                            "(stale build?)")
        try:
            doc = fitz.open(static)
        except Exception as exc:
            checks.append(("cv pdf " + lang,
                           ["cannot open PDF: %s" % exc]))
            continue
        if not 1 <= doc.page_count <= 2:
            failures.append("%d pages, want 1-2" % doc.page_count)
        text = _pdf_text(doc)
        for alternatives in CV_FACTS[lang]:
            if not any(alt in text for alt in alternatives):
                failures.append("missing fact: %s"
                                % " / ".join(alternatives))
        lowered = text.casefold()
        for phrase in CV_BANNED:
            if phrase.casefold() in lowered:
                failures.append("banned phrase present: %r" % phrase)
        min_size = None
        clipped = set()
        for pno, page in enumerate(doc, 1):
            rect = page.rect
            if abs(rect.width - 595) > 3 or abs(rect.height - 842) > 3:
                failures.append("page %d is %.0fx%.0f pt, want A4"
                                % (pno, rect.width, rect.height))
            if page.get_images():
                failures.append("page %d embeds an image (no photos)"
                                % pno)
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        if not span["text"].strip():
                            continue
                        size = span["size"]
                        min_size = (size if min_size is None
                                    else min(min_size, size))
                        x0, y0, x1, y1 = span["bbox"]
                        if (x0 < rect.x0 - 1 or y0 < rect.y0 - 1
                                or x1 > rect.x1 + 1
                                or y1 > rect.y1 + 1):
                            clipped.add("page %d: text outside the page "
                                        "(clipped): %r"
                                        % (pno, span["text"][:40]))
        failures.extend(sorted(clipped))
        if min_size is not None and min_size < 8:
            failures.append("font size %.1f pt < 8 pt (unreadable)"
                            % min_size)
        doc.close()
        checks.append(("cv pdf " + lang, failures))

    return checks


def check_repos():
    """Repositories page: every GitHub repo and Hugging Face model linked,
    al-folio-style dark pin cards, and the page reachable from the menu."""
    checks = []
    data = REPO_DATA
    repos = [r for r in data["repos"] if r["name"] not in HIDDEN_REPOS]
    hidden = [r for r in data["repos"] if r["name"] in HIDDEN_REPOS]
    models = data["models"]
    for route, heading in (("/repositories/", "Repositorios"),
                           ("/en/repositories/", "Repositories")):
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
            checks.append(("repos " + route, failures))
            continue
        if not re.search(r"<h1[^>]*>\s*%s\s*</h1>" % re.escape(heading), text):
            failures.append("missing h1 %r" % heading)
        cards = len(re.findall(r'<a class=[^>]*repoCard', text))
        if cards != len(repos) + 1:  # +1 = the GitHub profile card
            failures.append("repo card count %d, expected %d"
                            % (cards, len(repos) + 1))
        model_cards = len(re.findall(r'<a class=[^>]*modelCard', text))
        if model_cards != len(models):
            failures.append("model card count %d, expected %d"
                            % (model_cards, len(models)))
        for repo in repos:
            if not _href_present(text, repo["url"]):
                failures.append("missing repo link: " + repo["url"])
            pin = ("github-stats-extended.vercel.app/api/pin/"
                   "?username=jparedesDS&amp;repo=" + repo["name"])
            if pin not in text:
                failures.append("missing dark pin for " + repo["name"])
        for repo in hidden:
            if repo["name"] in text:
                failures.append("hidden repo shown: " + repo["name"])
        for tag in HIDDEN_MODEL_TAGS:
            if re.search(r"\b%s\b" % re.escape(tag), text, re.I):
                failures.append("hidden model tag shown: " + tag)
        for model in models:
            if not _href_present(text, model["url"]):
                failures.append("missing model link: " + model["url"])
        if "theme=default" in text or "theme=light" in text:
            failures.append("non-dark card theme present")
        if "theme=dark" not in text:
            failures.append("dark card theme missing")
        if "modelPin" not in text or "data-testid=hearts" not in text:
            failures.append("Hugging Face cards do not mirror the GitHub pin with hearts")
        if not all(str(m["likes"]) in text for m in models):
            failures.append("Hugging Face like counts missing from the pin cards")
        menu_path = "/en/repositories/" if route.startswith("/en") \
            else "/repositories/"
        if not _href_present(text, menu_path):
            failures.append("repos page not linked in the menu")
        if len(re.findall(r"class=reposMore", text)) != 2:
            failures.append("expected two show-more buttons")
        page_css = _site_css()
        if not re.search(r"\.repoGrid\s+\.repoExtra\s*,\s*\.modelGrid\s+"
                         r"\.modelExtra\s*\{\s*display:\s*none", page_css):
            failures.append("extra repo cards are not hidden by default")
        if not re.search(r"\.repoGrid\.expanded\s+\.repoExtra\s*,\s*"
                         r"\.modelGrid\.expanded\s+\.modelExtra\s*\{\s*"
                         r"display:\s*block", page_css):
            failures.append("expanded repo cards do not become visible")
        if len(re.findall(r'class="repoCard repoExtra"', text)) != max(0, len(repos) - 9):
            failures.append("wrong number of collapsed repo cards")
        if len(re.findall(r'class="modelCard modelExtra"', text)) != max(0, len(models) - 9):
            failures.append("wrong number of collapsed model cards")
        card_hrefs = [m.group(1).strip('"') for m in re.finditer(
            r'class=repoCard[^>]*?href=([^ >]+)', text)]
        # The first card is the GitHub profile, then the top 9 by stars.
        expected = ["https://github.com/" + data["github_user"]] + [
            r["url"] for r in sorted(
                repos, key=lambda x: (x["archived"], -x["stars"]))[:9]]
        if card_hrefs[:len(expected)] != expected:
            failures.append("GitHub cards are not active-first by stars")
        model_hrefs = [m.group(1).strip('"') for m in re.finditer(
            r'class=modelCard[^>]*?href=([^ >]+)', text)]
        expected_models = [m["url"] for m in sorted(
            models, key=lambda x: -x["likes"])[:9]]
        if model_hrefs[:len(expected_models)] != expected_models:
            failures.append("Hugging Face cards are not sorted by likes")
        checks.append(("repos " + route, failures))
    return checks


def check_ui():
    """Local UI preferences: selector at the right, no page zoom, compact
    GitHub-style stack chips, narrower project cards, no client name on
    the Projects page. Checks the built output, not the templates."""
    checks = []
    css_parts = []
    for style in (ROOT / "dist").rglob("*.css"):
        css_parts.append(style.read_text(encoding="utf-8"))
    home = (ROOT / "dist/index.html").read_text(encoding="utf-8")
    inline = re.search(r"<style>(.*?)</style>", home, re.S)
    if inline:
        css_parts.append(inline.group(1))
    css = re.sub(r"\s+", "", "".join(css_parts))

    failures = []
    if "zoom:1.25" in css:
        failures.append("125% page zoom is still present")
    checks.append(("ui default zoom", failures))

    failures = []
    if ".stackList{display:flex" not in css:
        failures.append("stack list is not a flex row")
    if "flex-wrap:wrap" not in css or "list-style:none" not in css:
        failures.append("stack chips lack wrapping or no-bullet styling")
    checks.append(("ui stack chips", failures))

    failures = []
    css_rules = (
        ".projectGallery{display:grid",
        ".projectRow{",
        "grid-template-columns:minmax(0,18rem)minmax(0,1fr)",
        ".projectRowimg{display:block",
        'content:"";position:absolute;inset:0',
        ".projectRow:has(.projectLinksa){cursor:pointer}",
        ".main.mainWide{max-width:var(--wide)}",
    )
    for rule in css_rules:
        if rule not in css:
            failures.append("gallery CSS missing: " + rule)
    if "left:50%;transform:translateX(-50%)" in re.sub(r"\s+", "", _site_css()):
        failures.append("old left:50%/translateX breakout is back")
    for route in ("/projects/", "/en/projects/",
                  "/repositories/", "/en/repositories/", "/cv/", "/en/cv/"):
        text, _ = _parse(route)
        if text is None or not re.search(
                r'<main\b[^>]*class="main mainWide"', text):
            failures.append("%s does not use the wide container" % route)
    checks.append(("ui gallery layout", failures))

    for route in ("/", "/en/"):
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
        else:
            menu = re.search(r"<nav\b[^>]*\bid=site-menu", text)
            selector = re.search(r"<nav\b[^>]*\bclass=langSwitchSite", text)
            if menu is None or selector is None or selector.start() < menu.start():
                failures.append("EN/ES selector is not after the menu")
        checks.append(("ui selector order " + route, failures))

    failures = []
    if ".headerLinks{margin-left:auto" not in css:
        failures.append("menu is not pushed to the right edge")
    if ".langSwitchSite{display:flex;align-items:center;gap:.4rem;margin-left:1.2rem" not in css:
        failures.append("EN/ES selector is not spaced after the menu")
    checks.append(("ui header right aligned", failures))

    for route in ("/projects/", "/en/projects/"):
        text, _ = _parse(route)
        failures = []
        main = _main_html(text or "")
        if "EIPSA" in main.replace(ERP_REPO, ""):
            failures.append("client name present in the Projects page")
        dead_repo = "https://github.com/jparedesDS/OCR-Identification-CS2-Weapons"
        live_repo = "https://github.com/jparedesDS/cs2-yolo12m-weapon-detection"
        if _href_present(text or "", dead_repo):
            failures.append("dead OCR repository link present")
        if not _href_present(text or "", live_repo):
            failures.append("weapon-detection repository link missing")
        checks.append(("ui projects links " + route, failures))

    text, _ = _parse("/")
    failures = []
    if text is None:
        failures.append("missing home page")
    else:
        gh = text.find("GitHub Profile")
        hf = text.find("Hugging Face Profile")
        if gh < 0 or hf < 0 or hf < gh:
            failures.append("Hugging Face icon is not after GitHub")
        if text and "M12.025 1.13" not in text:
            failures.append("official Hugging Face icon path is missing")
    checks.append(("ui social icons", failures))

    failures = []
    match = re.search(r"\.activeProjectsLabel\{([^}]*)\}", css)
    if match is None or "font-size:.92rem" not in match.group(1):
        failures.append("Active projects label was not enlarged")
    checks.append(("ui active projects label", failures))

    for route, expected in ABOUT_SECTIONS.items():
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
        else:
            heads = [m.group(1).strip() for m in re.finditer(
                r"<h2\b[^>]*>\s*([^<]+?)\s*</h2>", text)]
            if heads != list(expected):
                failures.append("section order %r, expected %r"
                                % (heads, list(expected)))
            if len(re.findall(r"class=resumeBlock", text)) < 5:
                failures.append("resume blocks missing")
            experience = ("Experience", "Education") if route == "/about/" \
                else ("Experiencia", "Formación")
            for heading in experience:
                section = _section_html(text, heading) or ""
                if "<ul" in section:
                    failures.append("bullets in %s; keep uniform explanations"
                                    % heading)
            repos_link = "/en/repositories/" if route == "/en/about/" \
                else "/repositories/"
            if not _href_present(text, repos_link):
                failures.append("no link to %s" % repos_link)
        checks.append(("ui about layout " + route, failures))

    for route in MENU_ROUTES:
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
        else:
            if "footerContact" not in text or "footerName" not in text:
                failures.append("footer contact block missing")
            if not _href_present(text, "https://buymeacoffee.com/jparedesds"):
                failures.append("Buy me a coffee missing from footer")
            if not _href_present(text, "https://ko-fi.com/jparedesds"):
                failures.append("Ko-fi missing from footer")
            elif (text.find("https://ko-fi.com/jparedesds")
                  > text.find("https://buymeacoffee.com/jparedesds")):
                failures.append("Ko-fi should come before Buy me a coffee")
        checks.append(("ui footer contact " + route, failures))

    blog_text, _ = _parse("/en/blog/")
    failures = []
    if blog_text is None or "profileSocial" not in blog_text:
        failures.append("blog social row is missing the shared icon list")
    if blog_text and "buymeacoffee.com/jparedesds" not in blog_text:
        failures.append("blog social row lacks Buy me a coffee")
    if blog_text and "ko-fi.com/jparedesds" not in blog_text:
        failures.append("blog social row lacks Ko-fi")
    checks.append(("ui blog socials", failures))

    for route in CONTACT_COPY:
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
        else:
            main = _main_html(text) or ""
            if "contactProject" in main or "<img" in main:
                failures.append("contact repeats project cards/images")
            if re.search(r'<main\b[^>]*class="main mainWide"', text):
                failures.append("contact should use the reading column")
        checks.append(("ui contact without project cards " + route, failures))

    for route, pdf in (("/cv/", "/resume-es.pdf"), ("/en/cv/", "/resume.pdf")):
        text, _ = _parse(route)
        failures = []
        if text is None:
            failures.append("missing page")
        else:
            if not re.search(r"<h1[^>]*>\s*CV\s*</h1>", text):
                failures.append("missing CV h1")
            tag = re.search(
                r'<a\b[^>]*href=(?:"%s"|%s)[^>]*>'
                % (re.escape(pdf), re.escape(pdf)), text)
            if tag is None:
                failures.append("no PDF download link " + pdf)
            elif "download" not in tag.group(0):
                failures.append("PDF link lacks download attribute")
            if len(re.findall(r"<h3\b", text)) < 6:
                failures.append("too few CV sections")
            if len(re.findall(r'class="?cvEntry', text)) < 5:
                failures.append("too few CV entries")
            if "Download CV" in text or "Descargar CV" in text:
                failures.append("old CTA label still present")
            if "cvSidebar" not in text or "cv-toc" not in text:
                failures.append("left CV sidebar missing")
            toc = re.search(r'<nav id=cv-toc>(.*?)</nav>', text, re.S)
            toc_links = len(re.findall(r"<a\b", toc.group(1))) if toc else 0
            if toc_links != 9:
                failures.append("expected 9 CV TOC links, found %d" % toc_links)
            if len(re.findall(r'class="?cvCard', text)) < 9:
                failures.append("CV content cards missing")
        checks.append(("ui cv page " + route, failures))

    for route in MENU_ROUTES:
        text, _ = _parse(route)
        failures = []
        if text is None or "~/CV" in text:
            failures.append("CV link is back in the top menu")
        checks.append(("ui cv menu " + route, failures))

    failures = []
    if not (ROOT / "scripts/update_repositories.py").is_file():
        failures.append("repository refresh script missing")
    workflow = (ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    if "update_repositories.py" not in workflow:
        failures.append("deploy workflow does not refresh repository data")
    checks.append(("ui auto refresh", failures))
    checks.extend(_check_regressions())
    return checks


def _check_regressions():
    """Bugs found by the 2026-12-30 review, kept from coming back."""
    checks = []

    # An id used twice makes #anchor links land on the wrong element
    # (both language panels of a post can share a heading). No page loads
    # the retired Pulse tracker either: its Worker no longer exists.
    repeated, pulse = [], []
    for page in sorted((ROOT / "dist").rglob("*.html")):
        name = page.relative_to(ROOT / "dist").as_posix()
        text = page.read_text(encoding="utf-8")
        if "pulse.subtitleme" in text:
            pulse.append(name)
        ids = re.findall(r"""<[a-z][^>]*?\sid=(?:"([^"]*)"|([^\s">]+))""",
                         re.sub(r"<script\b.*?</script>", "", text,
                                flags=re.S))
        ids = [a or b for a, b in ids]
        twice = sorted({i for i in ids if ids.count(i) > 1})
        if twice:
            repeated.append("%s: %s" % (name, ", ".join(twice)))
    checks.append(("ui unique ids", repeated))
    checks.append(("ui no dead tracker", pulse))

    # Page 2 onwards of the blog lists other posts than page 1, so each
    # one is its own canonical URL and has its own title.
    failures = []
    titles = set()
    pages = sorted((ROOT / "dist/en/blog/page").glob("*/index.html"))
    for page in pages:
        number = page.parent.name
        if number == "1":
            continue
        route = "/en/blog/page/%s/" % number
        text, parser = _parse(route)
        if _norm(parser.canonical or "") != route:
            failures.append("%s canonical is %r" % (route, parser.canonical))
        title = re.search(r"<title>(.*?)</title>", text, re.S).group(1)
        if title in titles or title == "Blog | Jose Paredes":
            failures.append("%s repeats the title %r" % (route, title))
        titles.add(title)
    checks.append(("ui blog pagination urls", failures))

    # The home page announces the blog feed, not a feed of site pages.
    for route in ("/", "/en/"):
        text, _ = _parse(route)
        feeds = [_attr(t, "href") for t in re.findall(r"<link\b[^>]*>", text)
                 if "application/rss+xml" in t]
        checks.append(("ui home feed " + route,
                       [] if [_norm(f) for f in feeds]
                       == ["/en/blog/index.xml"] else ["feeds: %r" % feeds]))

    # The CV sidebar offers the same sections as the header menu, and its
    # blog link skips the /blog/ redirect and keeps the language.
    for route, mods, blog in (
            ("/cv/", "/mods/", "/en/blog/"),
            ("/en/cv/", "/en/mods/", "/en/blog/?lang=en")):
        text, _ = _parse(route)
        side = re.search(r"cvSideSite.*?</nav>", text, re.S).group(0)
        failures = ["no sidebar link to " + href for href in (mods, blog)
                    if not re.search(r'href="?%s(?=["\s>])'
                                     % re.escape(href), side)]
        checks.append(("ui cv sidebar " + route, failures))

    # The blog lives under /en/: every one of its pages must point its
    # header and footer back to the Spanish site for readers in Spanish.
    failures = []
    for route in ("/en/blog/", "/en/blog/search/", "/en/blog/tags/",
                  "/en/blog/tags/hls/", "/en/blog/archives/",
                  "/en/blog/faq/", *PUBLISHED_POSTS):
        text, _ = _parse(route)
        if (text or "").count("blogSiteLanguage") < 2:
            failures.append(route + " keeps the English header links")
    checks.append(("ui blog header language", failures))

    # Whoever already chose must be able to choose again.
    consent = (ROOT / "static/consent.js").read_text(encoding="utf-8")
    checks.append(("ui consent reset", []
                   if -1 < consent.find("window.gaConsentReset =")
                   < consent.find("if (choice === 'granted')")
                   else ["gaConsentReset is defined after the early return"]))
    return checks


def check_route(route):
    """Return failure messages for one route (empty list = pass)."""
    path = page(route)
    if not path.is_file():
        return ["missing file " + str(path.relative_to(ROOT))]
    failures = []
    if path.suffix == ".html":
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            return ["invalid UTF-8: %s" % exc]
        if route in REDIRECT_STUBS:
            parser = _RefreshParser()
            parser.feed(text)
            parser.close()
            if not parser.has_refresh:
                failures.append("redirect stub has no <meta http-equiv=refresh>")
            elif not parser.targets:
                failures.append("redirect stub has no nonempty url= target in refresh content")
        elif "<main" not in text:
            failures.append("HTML page has no <main")
    if route == "/en/blog/index.json":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            failures.append("invalid JSON: %s" % exc)
        else:
            if not isinstance(data, list):
                failures.append("expected a list, got " + type(data).__name__)
            elif len(data) != len(ARTICLE_ROUTES):
                failures.append("expected exactly %d elements, got %d"
                                % (len(ARTICLE_ROUTES), len(data)))
    return failures


def main():
    passed = 0
    for route in ROUTES:
        failures = check_route(route)
        if failures:
            print("FAIL %s: %s" % (route, "; ".join(failures)))
        else:
            print("PASS " + route)
            passed += 1
    i18n_checks = check_i18n()
    i18n_passed = 0
    for label, failures in i18n_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            i18n_passed += 1
    hire_checks = check_hiring()
    hire_passed = 0
    for label, failures in hire_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            hire_passed += 1
    project_checks = check_projects()
    project_passed = 0
    for label, failures in project_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            project_passed += 1
    mods_checks = check_mods()
    mods_passed = 0
    for label, failures in mods_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            mods_passed += 1
    about_checks = check_about()
    about_passed = 0
    for label, failures in about_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            about_passed += 1
    positioning_checks = check_positioning()
    positioning_passed = 0
    for label, failures in positioning_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            positioning_passed += 1
    contact_checks = check_contact()
    contact_passed = 0
    for label, failures in contact_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            contact_passed += 1
    sharing_checks = check_sharing()
    sharing_passed = 0
    for label, failures in sharing_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            sharing_passed += 1
    seo_checks = check_seo()
    seo_passed = 0
    for label, failures in seo_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            seo_passed += 1
    notfound_checks = check_404()
    notfound_passed = 0
    for label, failures in notfound_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            notfound_passed += 1
    menu_checks = check_menu()
    menu_passed = 0
    for label, failures in menu_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            menu_passed += 1
    privacy_checks = check_privacy()
    privacy_passed = 0
    for label, failures in privacy_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            privacy_passed += 1
    cv_checks = check_cv()
    cv_passed = 0
    for label, failures in cv_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            cv_passed += 1
    repos_checks = check_repos()
    repos_passed = 0
    for label, failures in repos_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            repos_passed += 1
    ui_checks = check_ui()
    ui_passed = 0
    for label, failures in ui_checks:
        if failures:
            print("FAIL %s: %s" % (label, "; ".join(failures)))
        else:
            print("PASS " + label)
            ui_passed += 1
    total = len(ROUTES)
    if (passed == total and i18n_passed == len(i18n_checks)
            and hire_passed == len(hire_checks)
            and project_passed == len(project_checks)
            and mods_passed == len(mods_checks)
            and about_passed == len(about_checks)
            and positioning_passed == len(positioning_checks)
            and contact_passed == len(contact_checks)
            and sharing_passed == len(sharing_checks)
            and seo_passed == len(seo_checks)
            and notfound_passed == len(notfound_checks)
            and menu_passed == len(menu_checks)
            and privacy_passed == len(privacy_checks)
            and cv_passed == len(cv_checks)
            and repos_passed == len(repos_checks)
            and ui_passed == len(ui_checks)):
        print("OK %d/%d" % (passed, total))
        return 0
    print("FAIL %d/%d" % (passed, total))
    return 1


if __name__ == "__main__":
    sys.exit(main())
