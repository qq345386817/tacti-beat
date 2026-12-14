#!/usr/bin/env python3
"""Refresh static page bodies while preserving canonical routes and reference content."""
import json
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
COPY = json.loads((ROOT / "content/home.json").read_text())
PRODUCT = json.loads((ROOT / "content/product.json").read_text())
REFERENCE = json.loads((ROOT / "content/help-reference.json").read_text())
METADATA = json.loads((ROOT / "content/store-metadata.json").read_text())["locales"]
LANGUAGES = {"en-US": "English", "zh-Hans": "简体中文", "zh-Hant": "繁體中文", "ja": "日本語", "ko": "한국어", "de-DE": "Deutsch", "fr-FR": "Français", "es-ES": "Español"}
LANGUAGE_LABELS = {"en-US": "Choose language", "zh-Hans": "选择语言", "zh-Hant": "選擇語言", "ja": "言語を選択", "ko": "언어 선택", "de-DE": "Sprache wählen", "fr-FR": "Choisir la langue", "es-ES": "Elegir idioma"}
BREADCRUMB_LABELS = {'en-US': 'Breadcrumb', 'zh-Hans': '当前位置', 'zh-Hant': '目前位置', 'ja': '現在の位置', 'ko': '현재 위치', 'de-DE': 'Brotkrümelnavigation', 'fr-FR': 'Fil d’Ariane', 'es-ES': 'Ruta de navegación'}
NEW_PAGES = json.loads((ROOT / 'content/localized-pages.json').read_text())
LANGUAGES.update({'ar': 'العربية', 'hi': 'हिन्दी', 'ru': 'Русский', 'tr': 'Türkçe', 'pl': 'Polski'})
LANGUAGE_LABELS.update({'ar': 'اختر اللغة', 'hi': 'भाषा चुनें', 'ru': 'Выбрать язык', 'tr': 'Dil seçin', 'pl': 'Wybierz język'})
BREADCRUMB_LABELS.update({'ar': 'مسار التنقل', 'hi': 'नेविगेशन पथ', 'ru': 'Путь навигации', 'tr': 'Gezinme yolu', 'pl': 'Ścieżka nawigacji'})
HREFLANG = {'en-US': 'en', 'de-DE': 'de', 'fr-FR': 'fr', 'es-ES': 'es'}
RTL = {'ar'}
STORE = "https://apps.apple.com/app/id6769032242"
VERSION = "20261214"
UPDATED = "2026-12-14"
ORIGIN = "https://tactibeat.luopeike.com"
TOPIC_FAQS = {
    'haptic-music-app': ['demos', 'saved'],
    'music-vibration-app': ['device', 'saved'],
    'live-audio-haptics': ['sources', 'other-apps'],
    'tactile-audio-accessibility': ['device', 'limits'],
}
ROUTES = ('', 'help', 'support', 'privacy-policy', *TOPIC_FAQS)


def alternates(route):
    return {**{HREFLANG.get(l, l): f'{ORIGIN}/{l}/{route}' for l in LANGUAGES},
            'x-default': f'{ORIGIN}/en-US/{route}'}


def seed(locale, route):
    """Assemble a new locale page from authored copy instead of cloning English."""
    c = NEW_PAGES[locale]
    title, description = c['titles'][route]
    canonical = f'{ORIGIN}/{locale}/{route}'
    direction = ' dir="rtl"' if locale in RTL else ''
    links = ''.join(f'<link rel="alternate" hreflang="{lang}" href="{href}">\n'
                    for lang, href in alternates(route).items())
    socials = {'og:type': 'website', 'og:url': canonical, 'og:site_name': 'TactiBeat',
               'og:locale': c['ogLocale'], 'og:title': title, 'og:description': description,
               'og:image': ORIGIN + '/assets/icon-512.png'}
    meta = ''.join(f'<meta property="{key}" content="{escape(value, quote=True)}">\n'
                   for key, value in socials.items())
    nav = ''.join(link(href, label) for href, label in zip(('./', 'help', 'support', 'privacy-policy'), c['nav']))
    intro = (f'<section class="hero"><h1>{escape(title.removesuffix(" | TactiBeat"))}</h1>'
             f'<p class="lead">{escape(c["effective"] if route == "privacy-policy" else description)}</p>'
             f'<div class="actions">{store_button(c["download"])}</div></section>')
    groups = c['sections'].get(route, [])
    if route in TOPIC_FAQS or route == 'support':
        sections = '<section class="section"><dl class="definition">' + ''.join(
            f'<dt>{escape(heading)}</dt><dd>{safe_copy(body)}</dd>' for heading, body in groups) + '</dl></section>'
    else:
        sections = ''.join(f'<section class="section"><h2>{escape(heading)}</h2><p>{safe_copy(body)}</p></section>'
                           for heading, body in groups)
    notice = f'<p class="notice">{escape(c["notice"])}</p>'
    if route == 'support':
        notice = f'<section class="section">{notice}</section>'
    return f'''<!DOCTYPE html>
<html lang="{locale}"{direction}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(description, quote=True)}">
<meta name="robots" content="index,follow">
{meta}<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{escape(title, quote=True)}">
<meta name="twitter:description" content="{escape(description, quote=True)}">
<meta name="twitter:image" content="{ORIGIN}/assets/icon-512.png">
<meta name="apple-itunes-app" content="app-id=6769032242, app-argument={STORE}">
<meta name="theme-color" content="#6D4AFF">
<script type="application/ld+json">{{}}</script>
<link rel="canonical" href="{canonical}">
<link rel="icon" href="../favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
<link rel="manifest" href="../site.webmanifest">
{links}<link rel="stylesheet" href="../style/base.css?v={VERSION}">
<title>{escape(title)}</title>
</head>
<body><nav class="nav">{nav}</nav>{intro}{sections}{notice}</body></html>'''


def safe_copy(value):
    email = 'cameoshell09@gmail.com'
    return escape(value).replace(email, f'<a href="mailto:{email}" dir="ltr">{email}</a>')


def screen_asset(locale, scene):
    if locale in NEW_PAGES:
        return f'../assets/screens/{locale}/{scene}.webp'
    return f'../assets/screens/{scene}.webp'


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source = source
        self.lines = source.splitlines(keepends=True)
        self.nav, self.links, self.paragraphs, self.sections = [], [], [], []
        self.depth, self.in_nav = 0, False
        self.anchor, self.paragraph = None, None
        self.language_label = ""
        self.stylesheet_tags = []
        self.h1 = ""
        self.in_h1 = False
        self.title = self.description = self.lang = ''
        self.in_title = False
        self.feed(source)

    def source_offset(self):
        line, col = self.getpos()
        return sum(map(len, self.lines[:line - 1])) + col

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html': self.lang = a.get('lang', '')
        if tag == 'title': self.in_title = True
        if tag == 'meta' and a.get('name') == 'description': self.description = a.get('content', '')
        if tag == "link" and a.get("rel") == "stylesheet" and urlsplit(a.get("href", "")).path == "../style/base.css":
            self.stylesheet_tags.append((self.get_starttag_text(), attrs))
        if tag == "nav" and a.get("class") == "nav":
            self.in_nav = True
        if tag == "a":
            self.anchor = {"href": a.get("href", ""), "text": "", "nav": self.in_nav}
        if tag == "p":
            self.paragraph = {"class": a.get("class", ""), "text": ""}
        if tag == "select":
            self.language_label = a.get("aria-label", "")
        if tag == "label":
            self.in_label = True
        if tag == "h1":
            self.in_h1 = True
        if tag == "section":
            if self.depth == 0:
                self.section_start = self.source_offset()
            self.depth += 1

    def handle_data(self, text):
        if self.anchor is not None:
            self.anchor["text"] += text
        if self.paragraph is not None:
            self.paragraph["text"] += text
        if getattr(self, "in_label", False):
            self.language_label = text
        if self.in_h1:
            self.h1 += text
        if self.in_title:
            self.title += text

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_nav = False
        if tag == "label":
            self.in_label = False
        if tag == "h1":
            self.in_h1 = False
        if tag == 'title': self.in_title = False
        if tag == "a" and self.anchor is not None:
            self.links.append(self.anchor)
            if self.anchor["nav"] and len(self.nav) < 4:
                self.nav.append(self.anchor)
            self.anchor = None
        if tag == "p" and self.paragraph is not None:
            self.paragraphs.append(self.paragraph)
            self.paragraph = None
        if tag == "section":
            self.depth -= 1
            if self.depth == 0:
                self.sections.append(self.source[self.section_start:self.source_offset() + len("</section>")])


def link(href, label, cls=""):
    return f'<a href="{escape(href, quote=True)}" class="{cls}">{escape(label)}</a>'


def store_button(label):
    return f'<a class="button primary app-store-button" href="{STORE}" rel="noopener"><img class="store-icon" src="../assets/app-store-icon.svg" alt="" aria-hidden="true" width="22" height="22">{escape(label)}</a>'


def primary_download_label(page):
    return next(a["text"] for a in page.links if a["href"] == STORE)


class PageHead(HTMLParser):
    def __init__(self, source, title, description, graph, route):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.title, self.description, self.graph = title, description, graph
        self.alternates = alternates(route)
        self.seen_alternates = set()
        self.in_title = self.in_json = False
        self.feed(source)

    def handle_decl(self, decl):
        self.parts.append('<!' + decl + '>')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.in_title = tag == 'title' or self.in_title
        self.in_json = (tag == 'script' and a.get('type') == 'application/ld+json') or self.in_json
        if tag == 'title':
            self.parts.append('<title>' + escape(self.title))
            return
        if tag == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'):
            lang = a['hreflang']
            languages = [lang]
            if lang == 'x-default':
                languages = [key for key in self.alternates if key not in self.seen_alternates]
            self.parts.append('\n  '.join(f'<link rel="alternate" hreflang="{key}" href="{self.alternates[key]}">'
                                           for key in languages if key in self.alternates))
            self.seen_alternates.update(languages)
            return
        field = a.get('name') or a.get('property')
        if tag == 'meta' and field in ('description', 'og:description', 'twitter:description', 'og:title', 'twitter:title'):
            a['content'] = self.title if field.endswith('title') else self.description
            self.parts.append('<meta ' + ' '.join(k + '="' + escape(v, quote=True) + '"' for k, v in a.items()) + '>')
        elif tag == 'meta' and field in ('og:image', 'twitter:image', 'twitter:card'):
            a['content'] = 'summary' if field == 'twitter:card' else ORIGIN + '/assets/icon-512.png'
            self.parts.append('<meta ' + ' '.join(k + '="' + escape(v, quote=True) + '"' for k, v in a.items()) + '>')
        else:
            self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.parts.append('</' + tag + '>')
        if tag == 'title': self.in_title = False
        if tag == 'script': self.in_json = False

    def handle_data(self, data):
        if self.in_title:
            return
        elif self.in_json:
            data = json.dumps(self.graph, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        self.parts.append(data)

    def handle_entityref(self, name):
        if not self.in_title: self.parts.append('&' + name + ';')

    def handle_charref(self, name):
        if not self.in_title: self.parts.append('&#' + name + ';')


def header(page, locale, route):
    nav = "".join(f'<a href="{escape(a["href"])}"' + (' aria-current="page"' if a["href"] == (route or "./") else "") + f'>{escape(a["text"])}</a>' for a in page.nav)
    options = "".join(f'<option value="../{key}/{route}"' + (' selected' if key == locale else '') + f'>{name}</option>' for key, name in LANGUAGES.items())
    fallback = "".join(link(f"../{key}/{route}", name) for key, name in LANGUAGES.items())
    header_cta = (
        f'<a class="button primary header-cta" href="{STORE}" rel="noopener" tabindex="-1">'
        f'<img class="store-icon" src="../assets/app-store-icon.svg" alt="" aria-hidden="true" width="18" height="18">'
        f'<span>{escape(primary_download_label(page))}</span></a>'
        if not route else ""
    )
    return f'''<a class="skip-link" href="#main-content">{escape(COPY[locale]["skip"])}</a>
<header class="site-header" data-scrolled="false" data-past-hero="false"><div class="topbar">
<a class="brand" href="./"><img src="../assets/apple-touch-icon.png" alt="" aria-hidden="true" width="36" height="36"><span>TactiBeat</span></a>
<nav class="nav" aria-label="TactiBeat">{nav}</nav>
<div class="header-tools">
<div class="language-picker topbar-language"><label class="sr-only" for="language-select">{escape(LANGUAGE_LABELS[locale])}</label>
<select id="language-select" class="language-select" onchange="if (this.value) window.location.href = this.value;">{options}</select>
<noscript><div class="language-noscript">{fallback}</div></noscript></div>{header_cta}
</div></div></header>'''


def footer(page, locale):
    ui = COPY[locale]["ui"]
    return (
        f'<footer class="site-footer" data-close-label="{escape(ui["closeDialog"], quote=True)}"><div class="container footer-inner">'
        '<a class="brand" href="./">TactiBeat</a>'
        '<nav aria-label="TactiBeat">'
        + "".join(link(a["href"], a["text"]) for a in page.nav[1:])
        + '</nav><span class="small">© TactiBeat</span></div></footer>'
        f'<button id="back-to-top" class="back-to-top" type="button" aria-label="{escape(ui["backToTop"])}">'
        '<svg viewBox="0 0 46 46" aria-hidden="true"><circle class="ring-track" cx="23" cy="23" r="20"></circle><circle class="ring-progress" cx="23" cy="23" r="20"></circle></svg>'
        '<span class="back-to-top-arrow" aria-hidden="true">&#8593;</span></button>'
    )


def questions(locale, route):
    items = PRODUCT[locale]['faq']
    if route in ('', 'help'): return items
    return [item for item in items if item['id'] in TOPIC_FAQS.get(route, [])]


def faq_section(locale, route, home_page=False):
    c = PRODUCT[locale]
    ui = COPY[locale]['ui']
    entries = ''.join(f'<details id="answer-{item["id"]}"><summary>{escape(item["q"])}</summary><p>{escape(item["a"])}</p></details>' for item in questions(locale, route))
    if home_page:
        return (
            f'<section class="home-section band-tint" id="faq"><div class="container reading" data-reveal>'
            f'<div class="section-heading"><p class="eyebrow">{escape(ui["faqEyebrow"])}</p><h2>{escape(c["faqHeading"])}</h2></div>'
            f'<div class="faq-list">{entries}</div></div></section>'
        )
    return f'<section class="section"><h2>{escape(c["faqHeading"])}</h2><div class="faq-list">{entries}</div></section>'


def presets_section(locale):
    c = PRODUCT[locale]
    presets = ''.join(f'<li>{escape(name)}</li>' for name in METADATA[locale]['presets'])
    settings = c['settingsBody'].format_map(METADATA[locale]['labels'])
    return f'<section class="section"><h2>{escape(c["presetsHeading"])}</h2><ul class="preset-list">{presets}</ul><p>{escape(settings)}</p></section>'


def reference_intro(page, locale, title, lead, include_help=True):
    download = primary_download_label(page)
    help_link = link('help', page.nav[1]['text'], 'text-link') if include_help else ''
    return f'<section class="hero"><p class="kicker">TactiBeat</p><h1>{escape(title)}</h1><p class="lead">{escape(lead)}</p><div class="actions">{store_button(download)}{help_link}</div></section>'


def reference_content(page, locale, route):
    c = PRODUCT[locale]
    if route == 'privacy-policy': return '\n'.join(page.sections)
    if route == 'help':
        notice = next(p['text'] for p in page.paragraphs if p['class'] == 'notice')
        steps = ''.join(f'<li>{escape(step)}</li>' for step in c['steps'])
        modes = ''.join(f'<li><strong>{escape(title)}</strong> {escape(body)}</li>' for title, body in COPY[locale]['modes'])
        guidance = ''.join('<section class="section"><h2>' + escape(section['heading']) + '</h2><ul>'
                           + ''.join('<li>' + escape(item) + '</li>' for item in section['items']) + '</ul></section>'
                           for section in REFERENCE[locale])
        return (reference_intro(page, locale, page.h1, c['helpLead'], include_help=False)
                + f'<section class="section"><h2>{escape(c["stepsHeading"])}</h2><ol>{steps}</ol></section>'
                + f'<section class="section"><h2>{escape(COPY[locale]["modeHeading"])}</h2><ul>{modes}</ul></section>'
                + presets_section(locale) + guidance + faq_section(locale, route)
                + f'<section class="section"><p class="notice">{escape(notice)}</p></section>')
    if route == 'support':
        return reference_intro(page, locale, page.h1, c['supportLead']) + '\n'.join(page.sections[1:])
    # Preserve the topic-specific examples; replace stale generic hero and FAQ copy.
    notice = next(p['text'] for p in page.paragraphs if p['class'] == 'notice')
    return (reference_intro(page, locale, page.title.removesuffix(' | TactiBeat'), c['routeLeads'][route])
            + page.sections[1] + presets_section(locale) + faq_section(locale, route)
            + f'<section class="section"><h2>{escape(COPY[locale]["resourcesHeading"])}</h2><div class="resource-links">'
            + ''.join(link(other, topic_title(locale, other)) for other in TOPIC_FAQS if other != route)
            + f'</div><p class="notice">{escape(notice)}</p></section>')


def structured_data(page, locale, route, title, description):
    canonical = f'{ORIGIN}/{locale}/{route}'
    graph = [
        {'@type': 'WebSite', '@id': ORIGIN + '/#website', 'url': ORIGIN + '/', 'name': 'TactiBeat', 'inLanguage': list(LANGUAGE_LABELS)},
        {'@type': 'SoftwareApplication', '@id': ORIGIN + '/#app', 'name': 'TactiBeat',
         'alternateName': METADATA[locale]['name'], 'operatingSystem': 'iOS', 'applicationCategory': 'MultimediaApplication',
         'identifier': '6769032242', 'url': STORE, 'downloadUrl': STORE,
         'image': ORIGIN + '/assets/icon-512.png', 'description': PRODUCT[locale]['summary'],
         'featureList': METADATA[locale]['presets'], 'inLanguage': list(LANGUAGE_LABELS)},
        {'@type': 'WebPage', '@id': canonical + '#webpage', 'url': canonical, 'name': title,
         'description': description, 'isPartOf': {'@id': ORIGIN + '/#website'},
         'about': {'@id': ORIGIN + '/#app'}, 'inLanguage': page.lang, 'dateModified': UPDATED},
    ]
    if route:
        graph.append({'@type': 'BreadcrumbList', '@id': canonical + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': page.nav[0]['text'], 'item': f'{ORIGIN}/{locale}/'},
            {'@type': 'ListItem', 'position': 2, 'name': title, 'item': canonical}]})
    faqs = questions(locale, route)
    if faqs:
        graph.append({'@type': 'FAQPage', '@id': canonical + '#faq', 'inLanguage': page.lang,
                      'isPartOf': {'@id': canonical + '#webpage'}, 'mainEntity': [
                          {'@type': 'Question', 'name': item['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': item['a']}}
                          for item in faqs]})
    return {'@context': 'https://schema.org', '@graph': graph}


def breadcrumb(page, locale, title):
    return f'<nav class="breadcrumb" aria-label="{BREADCRUMB_LABELS[locale]}">{link("./", page.nav[0]["text"])}<span aria-hidden="true"> / </span><span aria-current="page">{escape(title)}</span></nav>'


def topic_title(locale, route):
    if locale in NEW_PAGES:
        return NEW_PAGES[locale]['titles'][route][0].removesuffix(' | TactiBeat')
    return Page((ROOT / locale / (route + '.html')).read_text()).title.removesuffix(' | TactiBeat')


def home(page, locale):
    c = COPY[locale]
    p = PRODUCT[locale]
    ui = c["ui"]
    download = primary_download_label(page)
    medical = next(para["text"] for para in page.paragraphs if para["class"] in ("notice", "medical-note"))
    compatibility = next(item['a'] for item in p['faq'] if item['id'] == 'sources')
    assets = ["analysis", "live", "stream"]

    hero_metrics = "".join(f'<li>{escape(item)}</li>' for item in ui["heroMetrics"])
    hero_pattern = (0.94, 0.42, 0.24, 0.18, 0.72, 0.34, 0.20, 0.56, 0.98, 0.46,
                    0.22, 0.16, 0.78, 0.38, 0.22, 0.62, 0.90, 0.40, 0.24, 0.20)
    hero_bars = "".join(f'<span class="hero-pulse-bar" style="--bar-h:{v:.2f}"></span>' for v in hero_pattern)
    hero_presets = "".join(
        f'<button type="button" class="hero-preset-btn" data-hero-mode="{i}" '
        f'aria-pressed="{"true" if i == 0 else "false"}">{escape(name)}</button>'
        for i, name in enumerate(METADATA[locale]['presets'][:2])
    )

    mode_steps = "".join(
        f'<article class="mode-step{" is-active" if i == 0 else ""}" data-mode-index="{i}" data-mode-key="{assets[i]}" data-reveal style="--stagger:{i}">'
        f'<h3 class="mode-title"><button type="button" class="mode-step-trigger" aria-pressed="{"true" if i == 0 else "false"}" aria-describedby="mode-description-{i}">'
        f'<span class="mode-number" aria-hidden="true">0{i + 1}</span><span>{escape(title)}</span><span class="mode-tag">{escape(ui["modeTags"][i])}</span></button></h3>'
        f'<p id="mode-description-{i}">{escape(description)}</p></article>'
        for i, (title, description) in enumerate(c["modes"])
    )
    mode_slides = "".join(
        f'<div class="stage-slide{" is-active" if i == 0 else ""}" data-stage-index="{i}">'
        f'<a class="screen-link {assets[i]}" href="{screen_asset(locale, assets[i])}" aria-label="{escape(c["imageLabel"])}: {escape(title)}">'
        f'<img src="{screen_asset(locale, assets[i])}" alt="{escape(title)}" width="1320" height="2868" loading="lazy" decoding="async">'
        f'<span class="screen-open-pill">{escape(c["imageLabel"])} <span class="screen-open-icon" aria-hidden="true">&#8599;</span></span></a></div>'
        for i, (title, _) in enumerate(c["modes"])
    )
    mode_dots = "".join(
        f'<button type="button" class="stage-dot{" is-active" if i == 0 else ""}" data-dot-index="{i}" aria-label="0{i + 1}: {escape(title)}" aria-pressed="{"true" if i == 0 else "false"}"></button>'
        for i, (title, _) in enumerate(c["modes"])
    )

    preset_chips = "".join(
        f'<li><button type="button" class="preset-chip" data-preset-index="{i}" data-hint="{escape(ui["presetHints"][i], quote=True)}" aria-pressed="{"true" if i == 0 else "false"}">{escape(name)}</button></li>'
        for i, name in enumerate(METADATA[locale]['presets'])
    )
    feel_pattern = (0.92, 0.22, 0.45, 0.18, 0.78, 0.24, 0.42, 0.20,
                    0.94, 0.22, 0.50, 0.18, 0.76, 0.26, 0.46, 0.22)
    feel_beats = "".join(
        f'<span class="feel-beat{" is-now" if i == 0 else ""}" style="--beat-h:{v:.2f}"></span>'
        for i, v in enumerate(feel_pattern)
    )
    meter_defaults = (72, 62, 64)
    feel_meters = "".join(
        f'<div class="feel-meter"><div class="feel-meter-label"><span>{escape(label)}</span><span data-feel-value>{val}%</span></div>'
        f'<div class="feel-meter-track"><div class="feel-meter-fill" data-feel-meter style="--meter:{val}%"></div></div></div>'
        for label, val in zip(ui["feelMetrics"], meter_defaults)
    )

    step_cards = "".join(
        f'<li class="step-card" data-reveal style="--stagger:{i}"><span class="step-num">0{i + 1}</span><p>{escape(step)}</p></li>'
        for i, step in enumerate(p["steps"])
    )

    routes = ["haptic-music-app", "music-vibration-app", "live-audio-haptics", "tactile-audio-accessibility"]
    resources = ""
    for route in routes:
        label = next((a["text"] for a in page.links if a["href"] == route), None)
        if label is None:
            label = topic_title(locale, route)
        resources += link(route, label)

    return f'''{header(page, locale, '')}
<main id="main-content">
<section class="home-hero"><div class="container hero-grid">
<div class="hero-copy">
<p class="hero-badge"><span class="pulse-dot" aria-hidden="true"></span><span>{escape(ui["heroBadge"])}</span></p>
<h1>TactiBeat</h1>
<p class="tagline"><span class="tagline-accent">{escape(c['tagline'])}</span></p>
<p class="lead">{escape(p['summary'])}</p>
<div class="actions">{store_button(download)}{link('#modes', c['explore'], 'button secondary')}</div>
<ul class="hero-metrics">{hero_metrics}</ul>
</div>
<div class="hero-stage">
<div class="acoustic-stage" data-playing="true" data-hero-preset="0">
<span class="acoustic-ripple" aria-hidden="true"></span>
<div class="stage-header">
<span class="stage-status"><span class="pulse-dot" aria-hidden="true"></span><span>{escape(ui["stageStatus"])}</span></span>
<button type="button" class="stage-toggle" data-hero-toggle data-play-label="{escape(ui["stagePlay"], quote=True)}" data-pause-label="{escape(ui["stagePause"], quote=True)}" aria-pressed="true"><span class="stage-toggle-icon" aria-hidden="true"></span><span data-hero-toggle-label>{escape(ui["stagePause"])}</span></button>
</div>
<figure class="hero-art"><img src="../assets/illustrations/sound-to-touch-v1.webp" alt="{escape(c['heroAlt'])}" width="2172" height="724" fetchpriority="high" decoding="async">
<div class="hero-pulse-strip" dir="ltr" aria-hidden="true">{hero_bars}</div>
<figcaption class="hero-caption">{escape(c['heroLabel'])}</figcaption></figure>
<div class="hero-preset-switch" role="group" aria-label="{escape(ui['tuneEyebrow'], quote=True)}">{hero_presets}</div>
<button class="stage-tap-hint" type="button" data-hero-pulse>{escape(ui['heroTapHint'])}</button>
</div>
</div>
</div></section>

<section class="home-section band-tint modes-section" id="modes"><div class="container">
<div class="section-heading" data-reveal><p class="eyebrow">{escape(ui["modesEyebrow"])}</p><h2>{escape(c['modeHeading'])}</h2></div>
<div class="modes-showcase" data-mode-showcase>
<div class="mode-steps">{mode_steps}</div>
<div class="mode-stage" data-active-mode="analysis" data-reveal style="--stagger:1">
<div class="stage-viewport">{mode_slides}</div>
<div class="stage-dots">{mode_dots}</div>
</div>
</div>
<p class="screen-note">{escape(c['screenNote'])}</p>
</div></section>

<section class="home-section tuning-section" id="tuning" data-feel-lab><div class="container tuning-grid">
<div class="tuning-controls" data-reveal>
<p class="eyebrow">{escape(ui["tuneEyebrow"])}</p>
<h2>{escape(c['tuneHeading'])}</h2>
<p class="lead">{escape(c['tuneBody'])}</p>
<ul class="preset-list preset-grid">{preset_chips}</ul>
<div class="feel-lab">
<div class="feel-lab-top">
<div class="feel-preset-status" aria-live="polite" aria-atomic="true">
<span class="feel-preset-name" data-feel-name>{escape(METADATA[locale]['presets'][0])}</span>
<p class="feel-preset-hint" data-feel-hint>{escape(ui["presetHints"][0])}</p>
</div>
<div class="feel-actions">
<button type="button" class="feel-btn pulse-trigger" data-feel-pulse>{escape(ui["pulseTap"])}</button>
<button type="button" class="feel-btn" data-feel-play data-play-label="{escape(ui["stagePlay"], quote=True)}" data-pause-label="{escape(ui["stagePause"], quote=True)}" aria-pressed="true">{escape(ui["stagePause"])}</button>
<button type="button" class="feel-btn" data-feel-sound aria-pressed="false" aria-label="{escape(ui["soundToggle"], quote=True)}" title="{escape(ui["soundToggle"], quote=True)}">&#9834;</button>
</div>
</div>
<div class="feel-timeline" dir="ltr" aria-hidden="true">{feel_beats}</div>
<div class="feel-meters">{feel_meters}</div>
<p class="feel-note">{escape(ui["previewNote"])}</p>
</div>
{link('help', c['tuneLink'], 'text-link')}
</div>
<div class="tuning-stage" data-reveal style="--stagger:1">
<span class="tuning-halo" aria-hidden="true"></span>
<a class="tuning-image" href="{screen_asset(locale, 'tuning')}" aria-label="{escape(c['imageLabel'])}">
<img src="{screen_asset(locale, 'tuning')}" alt="{escape(c['tuneAlt'])}" width="1320" height="2868" loading="lazy" decoding="async">
<span class="screen-open-pill">{escape(c["imageLabel"])} <span class="screen-open-icon" aria-hidden="true">&#8599;</span></span>
</a>
</div>
</div></section>

<section class="home-section band-tint steps-section" id="steps"><div class="container">
<div class="section-heading" data-reveal><p class="eyebrow">{escape(ui["stepsEyebrow"])}</p><h2>{escape(p['stepsHeading'])}</h2></div>
<ol class="steps-grid">{step_cards}</ol>
</div></section>

<section class="home-section compatibility" id="compatibility"><div class="container">
<div class="section-heading" data-reveal><p class="eyebrow">{escape(ui["compatEyebrow"])}</p><h2>{escape(c['compatHeading'])}</h2></div>
<div class="compat-grid" data-reveal style="--stagger:1">
<div class="compat-card"><h3>{escape(ui["compatTitles"][0])}</h3><p>{escape(c['compatDevice'])}</p></div>
<div class="compat-card"><h3>{escape(ui["compatTitles"][1])}</h3><p>{escape(compatibility)}</p></div>
</div>
<p class="medical-note" data-reveal style="--stagger:2">{escape(medical)}</p>
</div></section>

{faq_section(locale, '', home_page=True)}

<section class="home-section resources" id="resources"><div class="container" data-reveal>
<div class="section-heading"><p class="eyebrow">{escape(ui["resourcesEyebrow"])}</p><h2>{escape(c['resourcesHeading'])}</h2></div>
<div class="resource-links">{resources}</div>
</div></section>

<section class="download-band"><div class="container">
<div class="download-card" data-reveal>
<img src="../assets/apple-touch-icon.png" alt="TactiBeat" width="72" height="72" loading="lazy">
<h2>{escape(c['endHeading'])}</h2>
{store_button(download)}
</div>
</div></section>
</main>{footer(page, locale)}'''


def main():
    assert set(COPY) == set(PRODUCT) == set(REFERENCE) == set(METADATA) == set(LANGUAGES)
    for locale in LANGUAGES:
        folder = ROOT / locale
        folder.mkdir(exist_ok=True)
        for route in ROUTES:
            path = folder / ((route or 'index') + '.html')
            source = seed(locale, route) if locale in NEW_PAGES else path.read_text()
            page = Page(source)
            assert len(page.nav) == 4, path
            head, marker, _ = source.partition("<body")
            assert marker and "</head>" in head, path
            assert len(page.stylesheet_tags) == 1, path
            for original, attrs in page.stylesheet_tags:
                updated = [(key, f'../style/base.css?v={VERSION}' if key == 'href' else value) for key, value in attrs]
                tag = '<link ' + ' '.join(key + '="' + escape(value, quote=True) + '"' for key, value in updated) + '>'
                head = head.replace(original, tag)
            route = '' if path.name == 'index.html' else path.stem
            c = PRODUCT[locale]
            title = c['seoTitle'] if not route else c['helpTitle'] if route == 'help' else page.title
            description = c['summary'] if not route else c['helpLead'] if route == 'help' else c['supportLead'] if route == 'support' else c['routeLeads'].get(route, page.description)
            description = c.get('seoDescriptions', {}).get(route, description)
            head = ''.join(PageHead(head, title, description, structured_data(page, locale, route, title, description), route).parts)
            head = re.sub(r'(?m)^[ \t]+\n', '', head)
            if path.name == "index.html":
                body = home(page, locale)
                css = ' class="home-page"'
            else:
                body = header(page, locale, path.stem) + '<main id="main-content" class="container document">' + breadcrumb(page, locale, title) + reference_content(page, locale, route) + '</main>' + footer(page, locale)
                css = ''
            script_tag = f'<script defer src="../assets/site.js?v={VERSION}"></script>'
            path.write_text(head + '<body' + css + '>\n' + body + '\n' + script_tag + '\n</body>\n</html>\n')
    ns, html_ns = 'http://www.sitemaps.org/schemas/sitemap/0.9', 'http://www.w3.org/1999/xhtml'
    ET.register_namespace('', ns)
    ET.register_namespace('xhtml', html_ns)
    sitemap = ET.Element(f'{{{ns}}}urlset')
    for locale in LANGUAGES:
        for route in ROUTES:
            entry = ET.SubElement(sitemap, f'{{{ns}}}url')
            ET.SubElement(entry, f'{{{ns}}}loc').text = f'{ORIGIN}/{locale}/{route}'
            ET.SubElement(entry, f'{{{ns}}}lastmod').text = UPDATED
            for lang, href in alternates(route).items():
                ET.SubElement(entry, f'{{{html_ns}}}link', rel='alternate', hreflang=lang, href=href)
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(ROOT / 'sitemap.xml', encoding='UTF-8', xml_declaration=True)
    print(f'Updated {len(LANGUAGES) * len(ROUTES)} localized pages and sitemap.')


if __name__ == "__main__":
    main()
